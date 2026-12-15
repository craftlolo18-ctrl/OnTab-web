from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home_view, name='home'),
    path('how-to-join/', views.how_to_join_view, name='how_to_join'),
    path('features/', views.features_view, name='features'),
    path('rules/', views.rules_view, name='rules'),
    path('streamers/', views.streamers_view, name='streamers'),
    path('team/', views.team_view, name='team'),
    path('blog/', views.blog_list_view, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail_view, name='blog_detail'),
    path('contact/', views.contact_view, name='contact'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Player Dashboard (Protected)
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/vmp/', views.dashboard_vmp_view, name='dashboard_vmp'),
    path('dashboard/tickets/', views.dashboard_tickets_view, name='dashboard_tickets'),
    path('dashboard/tickets/new/', views.dashboard_new_ticket_view, name='dashboard_new_ticket'),
    path('dashboard/tickets/<int:ticket_id>/', views.dashboard_ticket_detail_view, name='dashboard_ticket_detail'),

    # Custom Server Admin Panel (Staff Protected)
    path('admin-panel/', views.admin_panel_dashboard_view, name='admin_panel_dashboard'),
    path('admin-panel/tickets/', views.admin_panel_tickets_view, name='admin_panel_tickets'),
    path('admin-panel/tickets/<int:ticket_id>/', views.admin_panel_ticket_detail_view, name='admin_panel_ticket_detail'),

    # Streamers CRUD
    path('admin-panel/streamers/', views.admin_panel_streamers_view, name='admin_panel_streamers'),
    path('admin-panel/streamers/edit/<int:streamer_id>/', views.admin_panel_streamer_edit_view, name='admin_panel_streamers_edit'),
    path('admin-panel/streamers/delete/<int:streamer_id>/', views.admin_panel_streamers_delete_view, name='admin_panel_streamers_delete'),
    path('admin-panel/streamers/sync/<int:streamer_id>/', views.admin_panel_streamer_sync_view, name='admin_panel_streamer_sync'),
    path('admin-panel/streamers/sync-all/', views.admin_panel_streamer_sync_all_view, name='admin_panel_streamer_sync_all'),

    # Team Members CRUD
    path('admin-panel/team/', views.admin_panel_team_view, name='admin_panel_team'),
    path('admin-panel/team/edit/<int:member_id>/', views.admin_panel_team_edit_view, name='admin_panel_team_edit'),
    path('admin-panel/team/delete/<int:member_id>/', views.admin_panel_team_delete_view, name='admin_panel_team_delete'),

    # Blog CRUD
    path('admin-panel/blog/', views.admin_panel_blog_view, name='admin_panel_blog'),
    path('admin-panel/blog/edit/<int:post_id>/', views.admin_panel_blog_edit_view, name='admin_panel_blog_edit'),
    path('admin-panel/blog/delete/<int:post_id>/', views.admin_panel_blog_delete_view, name='admin_panel_blog_delete'),

    # Features CRUD
    path('admin-panel/features/', views.admin_panel_features_view, name='admin_panel_features'),
    path('admin-panel/features/edit/<int:feature_id>/', views.admin_panel_feature_edit_view, name='admin_panel_features_edit'),
    path('admin-panel/features/delete/<int:feature_id>/', views.admin_panel_features_delete_view, name='admin_panel_features_delete'),

    # Onboarding Steps CRUD
    path('admin-panel/onboarding/', views.admin_panel_onboarding_view, name='admin_panel_onboarding'),
    path('admin-panel/onboarding/edit/<int:step_id>/', views.admin_panel_onboarding_edit_view, name='admin_panel_onboarding_edit'),
    path('admin-panel/onboarding/delete/<int:step_id>/', views.admin_panel_onboarding_delete_view, name='admin_panel_onboarding_delete'),

    # Rules CRUD
    path('admin-panel/rules/', views.admin_panel_rules_view, name='admin_panel_rules'),
    path('admin-panel/rules/edit/<int:rule_id>/', views.admin_panel_rule_edit_view, name='admin_panel_rules_edit'),
    path('admin-panel/rules/delete/<int:rule_id>/', views.admin_panel_rules_delete_view, name='admin_panel_rules_delete'),

    # APIs
    path('api/status/', views.api_server_status, name='api_status'),
    path('api/streamer/fetch-info/', views.api_streamer_fetch_info, name='api_streamer_fetch_info'),
    path('api/streamers/live-data/', views.api_streamers_live_data, name='api_streamers_live_data'),
]
