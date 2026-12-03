import os
from flask import Blueprint, request, jsonify, session
from backend.database import db_session
from backend.models import Order, Cart, QueueToken, Canteen, OrderStatusHistory
from backend.auth import login_required, log_audit
from backend.services.order_service import create_order
from backend.services.inventory_service import restore_stock

order_bp = Blueprint("order_bp", __name__)

@order_bp.route("/api/orders/checkout", methods=["POST"])
@login_required
def checkout():
    user_id = session.get("user_id")
    s = db_session()

    cart = s.query(Cart).filter_by(user_id=user_id).first()
    if not cart or not cart.items or len(cart.items) == 0:
        return jsonify({"success": False, "error": "Cart is empty. Please add items before checking out."}), 400

    if not cart.canteen_id:
        return jsonify({"success": False, "error": "Invalid cart state. No canteen specified."}), 400

    data = request.get_json() or {}
    payment_method = data.get("payment_method", "UPI_DEMO")
    pickup_notes = data.get("pickup_notes", "")
    is_demo = bool(data.get("is_demo", False) or payment_method in ("DEMO", "UPI_DEMO", "FACULTY_DEMO"))

    from backend.models import User
    user = s.query(User).filter_by(id=user_id).first()

    items_input = [{"product_id": ci.product_id, "quantity": ci.quantity} for ci in cart.items]

    try:
        order, queue_token, b64_qr = create_order(
            session=s,
            user=user,
            canteen_id=cart.canteen_id,
            items_input=items_input,
            payment_method=payment_method,
            pickup_notes=pickup_notes,
            is_demo=is_demo
        )

        log_audit(
            action="ORDER_PLACED",
            entity_type="ORDER",
            entity_id=order.id,
            details=f"Order {order.order_number} created with token {queue_token.token_number} (Amount: INR {order.total_amount})"
        )

        return jsonify({
            "success": True,
            "message": "Order placed successfully! Your queue token has been generated.",
            "order": order.to_dict(),
            "token": queue_token.token_number,
            "qr_code_b64": b64_qr
        }), 201

    except ValueError as ve:
        s.rollback()
        return jsonify({"success": False, "error": str(ve)}), 400
    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Checkout failed: {str(e)}"}), 500


@order_bp.route("/api/orders/preview-qr", methods=["GET"])
def preview_checkout_qr():
    """Generates authentic UPI QR code for the current checkout total amount"""
    amount = request.args.get("amount", "0.00")
    canteen = request.args.get("canteen", "REC Canteen Outlet")
    upi_payload = f"upi://pay?pa=rec.canteen@rajalakshmi.edu.in&pn=REC%20Canteen%20Connect&am={amount}&cu=INR&tn={canteen.replace(' ', '%20')}"

    import qrcode
    from io import BytesIO
    import base64
    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data(upi_payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#2E1065", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    b64_qr = f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"
    return jsonify({"success": True, "qr_code_b64": b64_qr, "payload": upi_payload})


@order_bp.route("/api/orders", methods=["GET"])
@login_required
def get_student_orders():
    user_id = session.get("user_id")
    s = db_session()

    orders = s.query(Order).filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    return jsonify({
        "success": True,
        "orders": [o.to_dict() for o in orders]
    })


@order_bp.route("/api/orders/<int:order_id>", methods=["GET"])
@login_required
def get_order_detail(order_id):
    user_id = session.get("user_id")
    s = db_session()

    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    # Allow student who placed order or admin to view
    is_admin = session.get("is_admin", False)
    if order.user_id != user_id and not is_admin:
        return jsonify({"success": False, "error": "Unauthorized access to order"}), 403

    # Ensure persistent QR image exists on disk for Order QR pass
    if order.queue_token and order.queue_token.qr_data:
        from backend.config import Config
        qr_file = os.path.join(Config.QR_FOLDER, f"{order.queue_token.token_number}.png")
        if not os.path.exists(qr_file):
            import qrcode
            os.makedirs(Config.QR_FOLDER, exist_ok=True)
            qr = qrcode.QRCode(version=1, box_size=8, border=3)
            qr.add_data(order.queue_token.qr_data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#3E1B5B", back_color="white")
            img.save(qr_file)

    order_dict = order.to_dict()
    order_dict["history"] = [h.to_dict() for h in order.status_history]

    from backend.services.queue_service import calculate_queue_position
    queue_data = calculate_queue_position(order, s)
    order_dict.update(queue_data)

    return jsonify({
        "success": True,
        "order": order_dict
    })


@order_bp.route("/api/orders/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel_order(order_id):
    user_id = session.get("user_id")
    s = db_session()

    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    is_admin = session.get("is_admin", False)
    if order.user_id != user_id and not is_admin:
        return jsonify({"success": False, "error": "Unauthorized"}), 403

    # Can only cancel if Placed or Accepted
    if order.order_status not in ("Placed", "Accepted"):
        return jsonify({
            "success": False,
            "error": f"Cannot cancel order in '{order.order_status}' state. Kitchen preparation has already commenced."
        }), 400

    try:
        # Restore inventory
        for item in order.items:
            restore_stock(s, item.product_id, item.quantity, order.order_number, reason="ORDER_CANCELLED_BY_STUDENT")

        order.order_status = "Cancelled"
        
        status_entry = OrderStatusHistory(
            order_id=order.id,
            status="Cancelled",
            changed_by=session.get("user_email", "student"),
            comment="Order cancelled by user."
        )
        s.add(status_entry)
        s.commit()

        log_audit("ORDER_CANCELLED", "ORDER", order.id, f"Order {order.order_number} cancelled and stock restored")

        return jsonify({
            "success": True,
            "message": "Order has been cancelled and reserved items restored to inventory.",
            "order": order.to_dict()
        })

    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Cancellation error: {str(e)}"}), 500


@order_bp.route("/api/queue/live", methods=["GET"])
def get_live_queue():
    """Public live queue display board without exposing student private details."""
    s = db_session()
    canteens = s.query(Canteen).filter_by(is_active=True).all()

    queue_board = []
    for c in canteens:
        # Fetch active orders for this canteen
        active_orders = s.query(Order).filter(
            Order.canteen_id == c.id,
            Order.order_status.in_(["Placed", "Accepted", "Preparing", "Ready for Pickup"])
        ).order_by(Order.created_at.asc()).all()

        ready_tokens = []
        preparing_tokens = []
        waiting_tokens = []

        for ord_obj in active_orders:
            tok = ord_obj.queue_token.token_number if ord_obj.queue_token else None
            if not tok:
                continue
            if ord_obj.order_status == "Ready for Pickup":
                ready_tokens.append(tok)
            elif ord_obj.order_status in ("Accepted", "Preparing"):
                preparing_tokens.append(tok)
            else:
                waiting_tokens.append(tok)

        queue_board.append({
            "canteen_id": c.id,
            "canteen_name": c.name,
            "canteen_code": c.code,
            "ready_for_pickup": ready_tokens,
            "now_preparing": preparing_tokens,
            "in_queue": waiting_tokens,
            "queue_length": len(waiting_tokens) + len(preparing_tokens),
            "estimated_wait_time_minutes": max(5, (len(preparing_tokens) + len(waiting_tokens)) * 4)
        })

    return jsonify({
        "success": True,
        "canteens_queue": queue_board
    })


# ========================================================
# FACULTY PRESENTATION & DEMO MODE ENDPOINTS
# ========================================================

@order_bp.route("/api/demo/checkout", methods=["POST"])
def demo_checkout():
    """
    Simulates faculty presentation demo ordering:
    - Creates an isolated demo order with is_demo=True
    - Generates queue token with REC-DEMO-XXX prefix
    - Does NOT exhaust real physical stock inventory
    - Does NOT charge real payment
    - Clearly flagged for presentation purposes
    """
    s = db_session()
    user_id = session.get("user_id")

    from backend.models import User, Product, Canteen
    user = None
    if user_id:
        user = s.query(User).filter_by(id=user_id).first()

    # Fallback to demo student if not logged in
    if not user:
        user = s.query(User).filter_by(email="student@rajalakshmi.edu.in").first()
        if not user:
            user = s.query(User).first()

    data = request.get_json() or {}
    canteen_id = data.get("canteen_id")
    items_input = data.get("items", [])

    # If no items provided, use user's active cart or generate popular demo snacks
    if not items_input or not canteen_id:
        cart = s.query(Cart).filter_by(user_id=user.id).first()
        if cart and cart.items and len(cart.items) > 0:
            canteen_id = cart.canteen_id
            items_input = [{"product_id": ci.product_id, "quantity": ci.quantity} for ci in cart.items]
        else:
            # Default to Black Bug (Canteen 1) with popular snacks
            canteen_id = 1
            demo_prods = s.query(Product).filter_by(canteen_id=1, is_active=True).limit(2).all()
            items_input = [{"product_id": p.id, "quantity": 1} for p in demo_prods]

    try:
        order, queue_token, b64_qr = create_order(
            session=s,
            user=user,
            canteen_id=canteen_id,
            items_input=items_input,
            payment_method="FACULTY_DEMO",
            pickup_notes="Live Faculty Presentation Demo Order",
            is_demo=True
        )

        log_audit(
            action="DEMO_ORDER_PLACED",
            entity_type="ORDER",
            entity_id=order.id,
            details=f"Faculty Demo Order {order.order_number} created with token {queue_token.token_number}"
        )

        return jsonify({
            "success": True,
            "message": "Demo order placed successfully! Token generated for faculty presentation.",
            "is_demo": True,
            "order": order.to_dict(),
            "token": queue_token.token_number,
            "qr_code_b64": b64_qr
        }), 201

    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Demo checkout failed: {str(e)}"}), 500


@order_bp.route("/api/demo/advance-status/<int:order_id>", methods=["POST"])
def demo_advance_status(order_id):
    """
    Simulates progressive order status transition for faculty presentation:
    Placed -> Accepted -> Preparing -> Ready for Pickup -> Completed
    """
    s = db_session()
    order = s.query(Order).filter_by(id=order_id).first()
    if not order:
        return jsonify({"success": False, "error": "Order not found"}), 404

    # Modern 3-stage canteen counter lifecycle: Placed (Confirmed) -> Verified -> Collected
    lifecycle = ["Placed", "Verified", "Collected"]
    # Map legacy intermediate statuses to Placed or Verified
    status_map = {
        "Placed": 0, "Confirmed": 0, "Accepted": 1, "Preparing": 1, "Ready for Pickup": 1,
        "Verified": 1, "Collected": 2, "Completed": 2
    }
    current_idx = status_map.get(order.order_status, 0)
    next_idx = min(current_idx + 1, len(lifecycle) - 1)
    next_status = lifecycle[next_idx]

    order.order_status = next_status

    # Record history
    hist = OrderStatusHistory(
        order_id=order.id,
        status=next_status,
        changed_by=session.get("user_email", "faculty.presenter@rajalakshmi.edu.in"),
        comment=f"Faculty presentation lifecycle progression to '{next_status}'"
    )
    s.add(hist)
    s.commit()

    return jsonify({
        "success": True,
        "message": f"Order status advanced to {next_status}",
        "order_status": next_status,
        "order": order.to_dict()
    })


@order_bp.route("/api/demo/reset", methods=["POST"])
def demo_reset():
    """
    Resets all demo presentation data without deleting real users, orders, or inventory.
    """
    s = db_session()
    try:
        demo_orders = s.query(Order).filter(
            (Order.is_demo == True) | (Order.order_number.like("REC-DEMO%"))
        ).all()

        count = len(demo_orders)
        for ord_obj in demo_orders:
            s.delete(ord_obj)

        s.commit()

        log_audit(
            action="DEMO_RESET",
            entity_type="SYSTEM",
            entity_id=None,
            details=f"Demo presentation data reset. Removed {count} demo records."
        )

        return jsonify({
            "success": True,
            "message": f"Demo data reset cleanly. Removed {count} demo order(s). Real data was preserved.",
            "deleted_count": count
        })
    except Exception as e:
        s.rollback()
        return jsonify({"success": False, "error": f"Failed to reset demo: {str(e)}"}), 500

