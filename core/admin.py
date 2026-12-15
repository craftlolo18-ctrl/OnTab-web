from django.contrib import admin
from .models import (
    ServerStat, Streamer, Rule, TeamMember, BlogPost,
    ContactMessage, VMPProfile, Ticket, TicketMessage
)

@admin.register(ServerStat)
class ServerStatAdmin(admin.ModelAdmin):
    list_display = ('server_name', 'online_players', 'max_players', 'ping_ms', 'uptime_percent', 'is_online', 'last_updated')

@admin.register(Streamer)
class StreamerAdmin(admin.ModelAdmin):
    list_display = ('name', 'platform', 'viewers', 'is_live')
    list_filter = ('platform', 'is_live')

@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'order')
    list_filter = ('category',)
    search_fields = ('title', 'description')

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'order')

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'author', 'is_published', 'created_at')
    list_filter = ('category', 'is_published')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'summary', 'content')

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact_info', 'subject', 'is_resolved', 'created_at')
    list_filter = ('is_resolved', 'created_at')
    search_fields = ('name', 'contact_info', 'subject', 'message')

@admin.register(VMPProfile)
class VMPProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'character_name', 'vmp_license', 'status', 'job', 'cash', 'bank')
    list_filter = ('status', 'job')
    search_fields = ('user__username', 'character_name', 'vmp_license')

class TicketMessageInline(admin.TabularInline):
    model = TicketMessage
    extra = 1

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'category', 'priority', 'status', 'updated_at')
    list_filter = ('status', 'category', 'priority')
    search_fields = ('title', 'user__username')
    inlines = [TicketMessageInline]
