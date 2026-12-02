from .models import Profile, Settings, User


def seed():
    """Create three users: complete, missing profile, missing settings. Idempotent."""
    alice, _ = User.objects.get_or_create(username="alice", defaults={"email": "alice@example.com"})
    profile, _ = Profile.objects.get_or_create(user=alice, defaults={"full_name": "Alice Doe", "bio": "Hi!"})
    Settings.objects.get_or_create(profile=profile, defaults={"theme": "dark", "language": "en"})

    bob, _ = User.objects.get_or_create(username="bob", defaults={"email": "bob@example.com"})

    carol, _ = User.objects.get_or_create(username="carol", defaults={"email": "carol@example.com"})
    Profile.objects.get_or_create(user=carol, defaults={"full_name": "Carol Roe"})

    return {"complete": alice.pk, "no_profile": bob.pk, "no_settings": carol.pk}
