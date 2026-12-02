from .models import User


def seed():
    ok = User.objects.create(username="alice", email="alice@example.com", age=30)
    bad_email = User.objects.create(username="bob", email="not-an-email", age=30)  # save() doesn't validate
    bad_ref = User.objects.create(username="carol", email="carol@example.com", age=25, referrer_id=9999)
    return {"ok": ok.pk, "invalid_data": bad_email.pk, "processing_failed": bad_ref.pk}
