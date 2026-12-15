from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User, AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.backends.db import SessionStore
from core import views
from core.models import (
    ServerStat, BlogPost, Rule, Ticket, TicketMessage, VMPProfile,
    Streamer, TeamMember, Feature, OnboardingStep, RulesDocument
)

class OneTabCompleteTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.player_user = User.objects.create_user(username='player1', password='password123')
        self.staff_user = User.objects.create_user(username='admin_staff', password='password123', is_staff=True)
        self.vmp_profile = VMPProfile.objects.create(
            user=self.player_user,
            character_name="Armin_Rad",
            vmp_license="vmp:123456789",
            status="linked"
        )
        self.server_stat = ServerStat.objects.create(
            server_name="One Tab Test",
            online_players=250,
            max_players=500,
            ping_ms=15,
            uptime_percent="99.9%"
        )
        self.ticket = Ticket.objects.create(
            user=self.player_user,
            title="درخواست رول استریمر",
            category="media",
            priority="medium",
            status="open"
        )
        self.ticket_msg = TicketMessage.objects.create(
            ticket=self.ticket,
            sender=self.player_user,
            message="لینک کانال استریم من در آپارات"
        )

    def _prepare_request(self, req, user=None):
        req.user = user or AnonymousUser()
        req.session = SessionStore()
        req._messages = FallbackStorage(req)
        return req

    def test_public_views(self):
        public_routes = [
            ('/', views.home_view),
            ('/how-to-join/', views.how_to_join_view),
            ('/features/', views.features_view),
            ('/rules/', views.rules_view),
            ('/streamers/', views.streamers_view),
            ('/team/', views.team_view),
            ('/blog/', views.blog_list_view),
            ('/contact/', views.contact_view),
            ('/login/', views.login_view),
            ('/register/', views.register_view),
        ]
        for path, view_func in public_routes:
            request = self._prepare_request(self.factory.get(path))
            response = view_func(request)
            self.assertEqual(response.status_code, 200, f"Route {path} failed with {response.status_code}")

    def test_dashboard_authenticated(self):
        req = self._prepare_request(self.factory.get('/dashboard/'), self.player_user)
        res = views.dashboard_view(req)
        self.assertEqual(res.status_code, 200)

        req = self._prepare_request(self.factory.get('/dashboard/vmp/'), self.player_user)
        res = views.dashboard_vmp_view(req)
        self.assertEqual(res.status_code, 200)

        req = self._prepare_request(self.factory.get('/dashboard/tickets/'), self.player_user)
        res = views.dashboard_tickets_view(req)
        self.assertEqual(res.status_code, 200)

    def test_ticket_creation_and_reply(self):
        req = self._prepare_request(self.factory.post('/dashboard/tickets/new/', {
            'title': 'مشکل اتصال کلاینت',
            'category': 'vmp',
            'priority': 'urgent',
            'message': 'کلاینت در لودینگ گیر میکند'
        }), self.player_user)
        res = views.dashboard_new_ticket_view(req)
        self.assertEqual(res.status_code, 302)
        new_ticket = Ticket.objects.filter(title='مشکل اتصال کلاینت').first()
        self.assertIsNotNone(new_ticket)
        self.assertEqual(new_ticket.messages.count(), 1)

    def test_admin_panel_access_and_crud(self):
        # 1. Non-staff user redirected
        req = self._prepare_request(self.factory.get('/admin-panel/'), self.player_user)
        res = views.admin_panel_dashboard_view(req)
        self.assertEqual(res.status_code, 302)

        # 2. Staff user allowed (200 OK)
        req = self._prepare_request(self.factory.get('/admin-panel/'), self.staff_user)
        res = views.admin_panel_dashboard_view(req)
        self.assertEqual(res.status_code, 200)

        # 3. Add & Edit Team Member
        req = self._prepare_request(self.factory.post('/admin-panel/team/', {
            'name': 'علی رضایی',
            'role': 'مدیر سرور',
            'telegram_url': 'https://t.me/ali',
            'instagram_url': 'https://instagram.com/ali',
            'order': 1
        }), self.staff_user)
        res = views.admin_panel_team_view(req)
        self.assertEqual(res.status_code, 302)
        member = TeamMember.objects.first()
        self.assertIsNotNone(member)
        self.assertEqual(member.telegram_url, 'https://t.me/ali')

        # Edit member's telegram url without delete
        req = self._prepare_request(self.factory.post(f'/admin-panel/team/edit/{member.id}/', {
            'name': 'علی رضایی',
            'role': 'مدیر ارشد سرور',
            'telegram_url': 'https://t.me/ali_new_telegram',
            'instagram_url': '',
            'order': 2
        }), self.staff_user)
        res = views.admin_panel_team_edit_view(req, member_id=member.id)
        self.assertEqual(res.status_code, 302)
        member.refresh_from_db()
        self.assertEqual(member.role, 'مدیر ارشد سرور')
        self.assertEqual(member.telegram_url, 'https://t.me/ali_new_telegram')
        self.assertEqual(member.instagram_url, '')

        # 4. Add & Edit Feature
        req = self._prepare_request(self.factory.post('/admin-panel/features/', {
            'pillar_number': '01',
            'title': 'تست ویژگی',
            'description': 'توضیحات تست ویژگی',
            'order': 1
        }), self.staff_user)
        res = views.admin_panel_features_view(req)
        self.assertEqual(res.status_code, 302)
        feature = Feature.objects.first()

        req = self._prepare_request(self.factory.post(f'/admin-panel/features/edit/{feature.id}/', {
            'pillar_number': '01',
            'title': 'تست ویژگی ویرایش‌شده',
            'description': 'توضیحات جدید',
            'order': 1
        }), self.staff_user)
        res = views.admin_panel_feature_edit_view(req, feature_id=feature.id)
        self.assertEqual(res.status_code, 302)
        feature.refresh_from_db()
        self.assertEqual(feature.title, 'تست ویژگی ویرایش‌شده')

        # 5. Add Streamer with ONLY URL (100% automated metadata)
        req = self._prepare_request(self.factory.post('/admin-panel/streamers/', {
            'channel_url': 'https://www.aparat.com/itspedi/live'
        }), self.staff_user)
        res = views.admin_panel_streamers_view(req)
        self.assertEqual(res.status_code, 302)
        streamer = Streamer.objects.first()
        self.assertIsNotNone(streamer)
        self.assertIn(streamer.name.lower(), ['itspedi', 'pedi'])
        self.assertEqual(streamer.platform, 'Aparat')
        self.assertEqual(streamer.category, 'VMP')
        self.assertTrue(streamer.is_vmp)
        self.assertTrue(len(streamer.thumbnail_url) > 0)

        # Single streamer live sync
        req = self._prepare_request(self.factory.post(f'/admin-panel/streamers/sync/{streamer.id}/'), self.staff_user)
        res = views.admin_panel_streamer_sync_view(req, streamer_id=streamer.id)
        self.assertEqual(res.status_code, 302)

        # Sync all streamers
        req = self._prepare_request(self.factory.post('/admin-panel/streamers/sync-all/'), self.staff_user)
        res = views.admin_panel_streamer_sync_all_view(req)
        self.assertEqual(res.status_code, 302)

        # Create a non-VMP streamer
        Streamer.objects.create(
            name='OtherStreamer',
            channel_url='https://twitch.tv/other',
            category='Dota 2',
            title='بازی دوتا ۲',
            viewers=50,
            is_live=True
        )

        # Test streamers_view only returns VMP streamer by default
        req = self._prepare_request(self.factory.get('/streamers/'))
        res = views.streamers_view(req)
        self.assertContains(res, streamer.name)
        self.assertNotContains(res, 'OtherStreamer')

        # Test streamers_view with all=true returns both
        req = self._prepare_request(self.factory.get('/streamers/?all=true'))
        res = views.streamers_view(req)
        self.assertContains(res, streamer.name)
        self.assertContains(res, 'OtherStreamer')

    def test_api_streamer_fetch_endpoint(self):
        req = self._prepare_request(self.factory.get('/api/streamer/fetch-info/?url=https://www.aparat.com/itspedi/live'))
        res = views.api_streamer_fetch_info(req)
        self.assertEqual(res.status_code, 200)
        import json
        data = json.loads(res.content.decode('utf-8'))
        self.assertEqual(data['platform'], 'Aparat')
        self.assertIn('category', data)
