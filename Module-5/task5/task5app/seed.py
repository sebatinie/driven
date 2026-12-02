from .models import Profile, Settings, User


def seed():
    """alice: fully set up | bob: no profile | carol: blank name | dave: profile but no settings."""
    alice, _ = User.objects.get_or_create(username="alice", defaults={"email": "alice@example.com"})
    p, _ = Profile.objects.get_or_create(user=alice, defaults={"full_name": "Alice Doe"})
    Settings.objects.get_or_create(profile=p)

    bob, _ = User.objects.get_or_create(username="bob", defaults={"email": "bob@example.com"})

    carol, _ = User.objects.get_or_create(username="carol", defaults={"email": "carol@example.com"})
    p, _ = Profile.objects.get_or_create(user=carol, defaults={"full_name": ""})
    Settings.objects.get_or_create(profile=p)

    dave, _ = User.objects.get_or_create(username="dave", defaults={"email": "dave@example.com"})
    Profile.objects.get_or_create(user=dave, defaults={"full_name": "Dave Poe"})

    return {"ok": alice.pk, "no_profile": bob.pk, "blank_name": carol.pk, "no_settings": dave.pk}
