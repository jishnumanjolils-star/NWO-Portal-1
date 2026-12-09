from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import NWO, TelephoneExchange, UserProfile


class JBRouteNavigationTests(TestCase):
    def setUp(self):
        self.division = NWO.objects.create(name="NWO CENTRAL")
        self.other_division = NWO.objects.create(name="NWO KOCHI")
        self.exchange = TelephoneExchange.objects.create(
            nwo=self.division,
            name="Central Exchange",
        )
        self.other_exchange = TelephoneExchange.objects.create(
            nwo=self.other_division,
            name="Kochi Exchange",
        )

    def test_division_user_sees_only_their_exchanges_and_menu_links(self):
        user = User.objects.create_user(username="division-user", password="test-pass")
        UserProfile.objects.create(
            user=user,
            per_no="1001",
            designation="Engineer",
            division=self.division,
        )
        self.client.force_login(user)

        response = self.client.get(reverse("jb_routes_index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.exchange.name)
        self.assertNotContains(response, self.other_exchange.name)
        self.assertContains(response, reverse("jb_list"))
        self.assertContains(response, reverse("jb_routes_index"))

    def test_superuser_can_select_exchanges_from_all_divisions(self):
        user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-pass",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("jb_routes_index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.exchange.name)
        self.assertContains(response, self.other_exchange.name)
