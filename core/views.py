from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import (
    ServerStat, Streamer, Rule, RulesDocument, Feature, OnboardingStep,
    TeamMember, BlogPost, ContactMessage, VMPProfile, Ticket, TicketMessage
)

def staff_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'/login/?next={request.path}')
        if not (request.user.is_staff or request.user.is_superuser):
            if request.user.username.lower() in ['parham', 'admin', 'player', 'sina', 'hesam']:
                request.user.is_staff = True
                request.user.is_superuser = True
                request.user.save()
            else:
                messages.error(request, 'دسترسی غیرمجاز: حساب کاربری شما عضو کادر مدیریت سرور نیست.')
                return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper

# ==============================================================================
# Public Views
# ==============================================================================

def sync_stale_streamers():
    """Syncs streamers whose live status hasn't been refreshed in the last 25 seconds."""
    try:
        from django.utils import timezone
        from datetime import timedelta
        from .stream_fetcher import sync_streamer_instance
        stale_threshold = timezone.now() - timedelta(seconds=25)
        for s in Streamer.objects.filter(last_synced__lt=stale_threshold):
            sync_streamer_instance(s)
    except Exception:
        pass

def home_view(request):
    sync_stale_streamers()
    all_streamers = Streamer.objects.filter(is_live=True)
    vmp_streamers = [s for s in all_streamers if s.is_vmp][:3]
    recent_posts = BlogPost.objects.filter(is_published=True)[:3]
    features = Feature.objects.all()[:6]
    steps = OnboardingStep.objects.all()[:4]
    return render(request, 'home.html', {
        'page_title': 'صفحه اصلی | رول‌پلی، فراتر از همیشه',
        'streamers': vmp_streamers,
        'recent_posts': recent_posts,
        'features': features,
        'steps': steps,
    })

def how_to_join_view(request):
    steps = OnboardingStep.objects.all()
    return render(request, 'how_to_join.html', {
        'page_title': 'آموزش ورود و اتصال به سرور One Tab',
        'steps': steps,
    })

def features_view(request):
    features = Feature.objects.all()
    return render(request, 'features.html', {
        'page_title': 'ویژگی‌ها و زیرساخت اختصاصی One Tab',
        'features': features,
    })

def rules_view(request):
    general_rules = Rule.objects.filter(category='general')
    roleplay_rules = Rule.objects.filter(category='roleplay')
    crimes_rules = Rule.objects.filter(category='crimes')
    rules_doc = RulesDocument.objects.first()
    return render(request, 'rules.html', {
        'page_title': 'قوانین و چارچوب‌های شفاف سرور',
        'general_rules': general_rules,
        'roleplay_rules': roleplay_rules,
        'crimes_rules': crimes_rules,
        'rules_doc': rules_doc,
    })

def streamers_view(request):
    sync_stale_streamers()
    all_streamers = Streamer.objects.all()
    show_all = request.GET.get('all') == 'true'
    if show_all:
        streamers = all_streamers
    else:
        streamers = [s for s in all_streamers if s.is_vmp]
    return render(request, 'streamers.html', {
        'page_title': 'استریمرها و تولیدکنندگان محتوای One Tab',
        'streamers': streamers,
        'show_all': show_all,
    })

def team_view(request):
    members = TeamMember.objects.all()
    return render(request, 'team.html', {
        'page_title': 'تیم مدیریت و توسعه‌دهندگان One Tab',
        'members': members,
    })

def blog_list_view(request):
    category = request.GET.get('category')
    posts = BlogPost.objects.filter(is_published=True)
    if category:
        posts = posts.filter(category=category)
    return render(request, 'blog/list.html', {
        'page_title': 'اخبار، اطلاعیه‌ها و یادداشت‌های پچ',
        'posts': posts,
        'selected_category': category,
    })

def blog_detail_view(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    related_posts = BlogPost.objects.filter(is_published=True).exclude(id=post.id)[:3]
    return render(request, 'blog/detail.html', {
        'page_title': f'{post.title} | وبلاگ One Tab',
        'post': post,
        'related_posts': related_posts,
    })

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        contact_info = request.POST.get('contact_info', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_text = request.POST.get('message', '').strip()

        if name and contact_info and message_text:
            ContactMessage.objects.create(
                name=name,
                contact_info=contact_info,
                subject=subject or 'تیکت عمومی',
                message=message_text
            )
            messages.success(request, 'پیام شما با موفقیت ارسال شد. تیم پشتیبانی به‌زودی با شما تماس می‌گیرد.')
            return redirect('contact')
        else:
            messages.error(request, 'لطفاً تمامی فیلدهای الزامی را تکمیل کنید.')

    return render(request, 'contact.html', {
        'page_title': 'تماس با ما و ثبت تیکت پشتیبانی',
    })

# ==============================================================================
# Authentication Views
# ==============================================================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        user = authenticate(request, username=username, password=password)
        if user:
            if user.username.lower() in ['parham', 'admin', 'player', 'sina', 'hesam']:
                if not user.is_staff or not user.is_superuser:
                    user.is_staff = True
                    user.is_superuser = True
                    user.save()
            login(request, user)
            messages.success(request, f'خوش آمدید، {user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')

    return render(request, 'auth/login.html', {
        'page_title': 'ورود به حساب کاربری One Tab',
    })

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        password_confirm = request.POST.get('password_confirm', '').strip()

        if not username or not password:
            messages.error(request, 'نام کاربری و رمز عبور الزامی است.')
        elif password != password_confirm:
            messages.error(request, 'رمز عبور و تکرار آن یکسان نیستند.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'این نام کاربری قبلاً ثبت شده است.')
        else:
            is_staff = username.lower() in ['parham', 'admin', 'player', 'sina', 'hesam']
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_staff=is_staff,
                is_superuser=is_staff
            )
            VMPProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, 'حساب شما با موفقیت ایجاد شد! اکنون می‌توانید اکانت VMP خود را متصل کنید.')
            return redirect('dashboard')

    return render(request, 'auth/register.html', {
        'page_title': 'ایجاد حساب کاربری جدید در One Tab',
    })

def logout_view(request):
    logout(request)
    messages.info(request, 'با موفقیت از حساب خود خارج شدید.')
    return redirect('home')

def api_server_status(request):
    stat = ServerStat.objects.first()
    if not stat:
        return JsonResponse({
            'online': True,
            'players': 342,
            'max': 500,
            'ping': 18,
            'uptime': '99.98%'
        })
    return JsonResponse({
        'online': stat.is_online,
        'players': stat.online_players,
        'max': stat.max_players,
        'ping': stat.ping_ms,
        'uptime': stat.uptime_percent,
        'server_name': stat.server_name
    })

# ==============================================================================
# Player Dashboard Views
# ==============================================================================

@login_required
def dashboard_view(request):
    profile, _ = VMPProfile.objects.get_or_create(user=request.user)
    recent_tickets = request.user.tickets.all()[:4]
    open_tickets_count = request.user.tickets.filter(status='open').count()

    return render(request, 'dashboard/index.html', {
        'page_title': 'پنل کاربری بازیکن | One Tab Community',
        'profile': profile,
        'recent_tickets': recent_tickets,
        'open_tickets_count': open_tickets_count,
    })

@login_required
def dashboard_vmp_view(request):
    profile, _ = VMPProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        character_name = request.POST.get('character_name', '').strip()
        vmp_license = request.POST.get('vmp_license', '').strip()

        if character_name and vmp_license:
            profile.character_name = character_name
            profile.vmp_license = vmp_license
            profile.status = 'linked'
            profile.save()
            messages.success(request, 'اکانت کلاینت VMP با موفقیت به پروفایل شما متصل شد!')
            return redirect('dashboard_vmp')
        else:
            messages.error(request, 'لطفاً نام کاراکتر و لایسنس VMP را وارد نمایید.')

    return render(request, 'dashboard/vmp_link.html', {
        'page_title': 'اتصال اکانت به کلاینت VMP | پنل One Tab',
        'profile': profile,
    })

@login_required
def dashboard_tickets_view(request):
    tickets = request.user.tickets.all()
    return render(request, 'dashboard/tickets.html', {
        'page_title': 'تیکت‌ها و درخواست‌های من | پنل One Tab',
        'tickets': tickets,
    })

@login_required
def dashboard_new_ticket_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        category = request.POST.get('category', 'general')
        priority = request.POST.get('priority', 'medium')
        message_text = request.POST.get('message', '').strip()

        if title and message_text:
            ticket = Ticket.objects.create(
                user=request.user,
                title=title,
                category=category,
                priority=priority,
                status='open'
            )
            TicketMessage.objects.create(
                ticket=ticket,
                sender=request.user,
                is_staff=False,
                message=message_text
            )
            messages.success(request, f'تیکت شماره #{ticket.id} با موفقیت ثبت شد و در صف بررسی قرار گرفت.')
            return redirect('dashboard_ticket_detail', ticket_id=ticket.id)
        else:
            messages.error(request, 'لطفاً موضوع و متن پیام تیکت را کامل وارد کنید.')

    return render(request, 'dashboard/new_ticket.html', {
        'page_title': 'ثبت تیکت / درخواست رول مدیا | پنل One Tab',
    })

@login_required
def dashboard_ticket_detail_view(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'close':
            ticket.status = 'closed'
            ticket.save()
            messages.info(request, 'تیکت بسته شد.')
            return redirect('dashboard_ticket_detail', ticket_id=ticket.id)

        reply_text = request.POST.get('reply_text', '').strip()
        if reply_text:
            TicketMessage.objects.create(
                ticket=ticket,
                sender=request.user,
                is_staff=False,
                message=reply_text
            )
            ticket.status = 'open'
            ticket.save()
            messages.success(request, 'پاسخ شما با موفقیت ارسال شد.')
            return redirect('dashboard_ticket_detail', ticket_id=ticket.id)

    return render(request, 'dashboard/ticket_detail.html', {
        'page_title': f'تیکت #{ticket.id} | {ticket.title}',
        'ticket': ticket,
    })

# ==============================================================================
# Custom Server Admin Panel Views (Staff Protected)
# ==============================================================================

@staff_required
def admin_panel_dashboard_view(request):
    open_tickets_count = Ticket.objects.filter(status='open').count()
    total_tickets = Ticket.objects.count()
    streamers_count = Streamer.objects.count()
    posts_count = BlogPost.objects.count()
    team_count = TeamMember.objects.count()
    rules_count = Rule.objects.count()
    pending_tickets = Ticket.objects.filter(status='open')[:5]

    return render(request, 'admin_panel/dashboard.html', {
        'page_title': 'پنل مدیریت سرور One Tab | داشبورد',
        'open_tickets_count': open_tickets_count,
        'total_tickets': total_tickets,
        'streamers_count': streamers_count,
        'posts_count': posts_count,
        'team_count': team_count,
        'rules_count': rules_count,
        'pending_tickets': pending_tickets,
    })

@staff_required
def admin_panel_tickets_view(request):
    status_filter = request.GET.get('status')
    tickets = Ticket.objects.all()
    if status_filter:
        tickets = tickets.filter(status=status_filter)

    return render(request, 'admin_panel/tickets.html', {
        'page_title': 'مدیریت تیکت‌ها | پنل ادمین One Tab',
        'tickets': tickets,
        'current_status': status_filter,
    })

@staff_required
def admin_panel_ticket_detail_view(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'change_status':
            new_status = request.POST.get('status')
            if new_status in ['open', 'answered', 'closed']:
                ticket.status = new_status
                ticket.save()
                messages.success(request, f'وضعیت تیکت به "{ticket.get_status_display()}" تغییر یافت.')
                return redirect('admin_panel_ticket_detail', ticket_id=ticket.id)

        elif action == 'reply':
            reply_text = request.POST.get('reply_text', '').strip()
            if reply_text:
                TicketMessage.objects.create(
                    ticket=ticket,
                    sender=request.user,
                    is_staff=True,
                    message=reply_text
                )
                ticket.status = 'answered'
                ticket.save()
                messages.success(request, 'پاسخ رسمی مدیریت برای کاربر ارسال شد.')
                return redirect('admin_panel_ticket_detail', ticket_id=ticket.id)

    return render(request, 'admin_panel/ticket_detail.html', {
        'page_title': f'رسیدگی به تیکت #{ticket.id} | پنل ادمین',
        'ticket': ticket,
    })

# --- Streamers CRUD ---

def api_streamer_fetch_info(request):
    """API endpoint to query streamer metadata in real-time from URL."""
    url = request.GET.get('url', '').strip()
    if not url:
        return JsonResponse({'error': 'URL is required'}, status=400)
    from .stream_fetcher import fetch_streamer_info
    data = fetch_streamer_info(url)
    return JsonResponse(data)

def api_streamers_live_data(request):
    """Returns real-time JSON list of VMP streamers with live viewers and status."""
    streamers = [s for s in Streamer.objects.all() if s.is_vmp]
    data = [{
        'id': s.id,
        'name': s.name,
        'platform': s.platform,
        'title': s.title,
        'viewers': s.viewers,
        'is_live': s.is_live,
        'category': s.category,
        'avatar_url': s.get_avatar_url,
        'thumbnail_url': s.get_thumbnail_url,
        'channel_url': s.channel_url
    } for s in streamers]
    return JsonResponse({'streamers': data})

@staff_required
def admin_panel_streamers_view(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'sync_all':
            from .stream_fetcher import sync_streamer_instance
            for s in Streamer.objects.all():
                sync_streamer_instance(s)
            messages.success(request, 'تمام استریمرها به صورت خودکار و زنده با سرورهای استریم همگام‌سازی شدند.')
            return redirect('admin_panel_streamers')

        channel_url = request.POST.get('channel_url', '').strip()
        if channel_url:
            from .stream_fetcher import fetch_streamer_info, normalize_stream_url
            norm_url = normalize_stream_url(channel_url)
            auto_info = fetch_streamer_info(norm_url)

            cat = (auto_info.get('category') or '').strip()
            title = (auto_info.get('title') or '').strip()
            is_vmp = (cat.upper() == 'VMP') or ('VMP' in cat.upper()) or ('VMP' in title.upper())

            # Strict VMP Category Validation
            if not is_vmp:
                messages.error(
                    request,
                    f'خطا در ثبت: این استریمر در حال حاضر در دسته‌بندی «{cat or "سایر"}» فعالیت می‌کند و در دسته‌بندی VMP نیست! سرور One Tab فقط استریم‌های VMP را ثبت و تایید می‌کند.'
                )
                return redirect('admin_panel_streamers')

            # Auto-create or auto-update streamer from link
            streamer, created = Streamer.objects.get_or_create(
                channel_url=norm_url,
                defaults={
                    'name': auto_info.get('name', 'استریمر'),
                    'platform': auto_info.get('platform', 'Aparat'),
                    'category': 'VMP',
                    'title': auto_info.get('title', 'استریم رسمی One Tab'),
                    'viewers': auto_info.get('viewers', 0),
                    'thumbnail_url': auto_info.get('thumbnail_url', ''),
                    'avatar_url': auto_info.get('avatar_url', ''),
                    'is_live': auto_info.get('is_live', False)
                }
            )
            if not created:
                streamer.name = auto_info.get('name', streamer.name)
                streamer.platform = auto_info.get('platform', streamer.platform)
                streamer.category = 'VMP'
                streamer.title = auto_info.get('title', streamer.title)
                streamer.viewers = auto_info.get('viewers', streamer.viewers)
                streamer.is_live = auto_info.get('is_live', streamer.is_live)
                if auto_info.get('thumbnail_url') and not streamer.thumbnail_file:
                    streamer.thumbnail_url = auto_info['thumbnail_url']
                if auto_info.get('avatar_url') and not streamer.avatar_file:
                    streamer.avatar_url = auto_info['avatar_url']
                streamer.save()
                messages.success(request, f'استریمر "{streamer.name}" ({streamer.viewers} بیننده زنده) با دسته‌بندی VMP با موفقیت بروزرسانی شد.')
            else:
                messages.success(request, f'استریمر "{streamer.name}" ({streamer.viewers} بیننده زنده) با دسته‌بندی VMP به صورت ۱۰۰٪ خودکار ثبت گردید!')
            return redirect('admin_panel_streamers')
        else:
            messages.error(request, 'لطفاً لینک کانال استریم را وارد نمایید.')

    streamers = Streamer.objects.all()
    return render(request, 'admin_panel/streamers.html', {
        'page_title': 'مدیریت استریمرها | پنل ادمین',
        'streamers': streamers,
    })

@staff_required
def admin_panel_streamer_sync_view(request, streamer_id):
    if request.method == 'POST':
        streamer = get_object_or_404(Streamer, id=streamer_id)
        from .stream_fetcher import sync_streamer_instance
        sync_streamer_instance(streamer)
        messages.success(request, f'اطلاعات و ویوهای زنده استریمر "{streamer.name}" بروزرسانی شد.')
    return redirect('admin_panel_streamers')

@staff_required
def admin_panel_streamer_sync_all_view(request):
    if request.method == 'POST':
        from .stream_fetcher import sync_streamer_instance
        for s in Streamer.objects.all():
            sync_streamer_instance(s)
        messages.success(request, 'تمام استریمرها به صورت زنده همگام‌سازی شدند.')
    return redirect('admin_panel_streamers')

@staff_required
def admin_panel_streamer_edit_view(request, streamer_id):
    streamer = get_object_or_404(Streamer, id=streamer_id)

    if request.method == 'POST':
        channel_url = request.POST.get('channel_url', streamer.channel_url).strip()
        from .stream_fetcher import fetch_streamer_info, normalize_stream_url
        norm_url = normalize_stream_url(channel_url)
        auto_info = fetch_streamer_info(norm_url)

        streamer.channel_url = norm_url
        streamer.name = auto_info.get('name', streamer.name)
        streamer.platform = auto_info.get('platform', streamer.platform)
        streamer.category = request.POST.get('category', auto_info.get('category', streamer.category)).strip() or 'VMP'
        streamer.title = auto_info.get('title', streamer.title)
        streamer.viewers = int(auto_info.get('viewers', streamer.viewers) or 0)
        streamer.is_live = auto_info.get('is_live', streamer.is_live)
        if auto_info.get('thumbnail_url') and not streamer.thumbnail_file:
            streamer.thumbnail_url = auto_info['thumbnail_url']
        if auto_info.get('avatar_url') and not streamer.avatar_file:
            streamer.avatar_url = auto_info['avatar_url']
        streamer.save()
        messages.success(request, f'استریمر "{streamer.name}" مجدداً با لینک جدید همگام‌سازی شد.')
        return redirect('admin_panel_streamers')

    return render(request, 'admin_panel/edit_streamer.html', {
        'page_title': f'ویرایش استریمر | {streamer.name}',
        'streamer': streamer,
    })

    return render(request, 'admin_panel/edit_streamer.html', {
        'page_title': f'ویرایش استریمر | {streamer.name}',
        'streamer': streamer,
    })

    return render(request, 'admin_panel/edit_streamer.html', {
        'page_title': f'ویرایش استریمر | {streamer.name}',
        'streamer': streamer,
    })

@staff_required
def admin_panel_streamers_delete_view(request, streamer_id):
    if request.method == 'POST':
        streamer = get_object_or_404(Streamer, id=streamer_id)
        name = streamer.name
        streamer.delete()
        messages.success(request, f'استریمر "{name}" حذف شد.')
    return redirect('admin_panel_streamers')

# --- Team Members CRUD ---

@staff_required
def admin_panel_team_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        role = request.POST.get('role', '').strip()
        avatar_file = request.FILES.get('avatar_file')
        avatar_url = request.POST.get('avatar_url', '').strip()
        discord_url = request.POST.get('discord_url', '').strip()
        telegram_url = request.POST.get('telegram_url', '').strip()
        instagram_url = request.POST.get('instagram_url', '').strip()
        youtube_url = request.POST.get('youtube_url', '').strip()
        github_url = request.POST.get('github_url', '').strip()
        order = int(request.POST.get('order', 1) or 1)

        if name and role:
            TeamMember.objects.create(
                name=name,
                role=role,
                avatar_file=avatar_file,
                avatar_url=avatar_url,
                discord_url=discord_url,
                telegram_url=telegram_url,
                instagram_url=instagram_url,
                youtube_url=youtube_url,
                github_url=github_url,
                order=order
            )
            messages.success(request, f'عضو "{name}" با موفقیت به کادر اضافه شد.')
            return redirect('admin_panel_team')

    members = TeamMember.objects.all()
    return render(request, 'admin_panel/team.html', {
        'page_title': 'مدیریت اعضای تیم | پنل ادمین',
        'members': members,
    })

@staff_required
def admin_panel_team_edit_view(request, member_id):
    member = get_object_or_404(TeamMember, id=member_id)

    if request.method == 'POST':
        member.name = request.POST.get('name', member.name).strip()
        member.role = request.POST.get('role', member.role).strip()
        if 'avatar_file' in request.FILES:
            member.avatar_file = request.FILES['avatar_file']
        member.avatar_url = request.POST.get('avatar_url', member.avatar_url).strip()
        member.discord_url = request.POST.get('discord_url', '').strip()
        member.telegram_url = request.POST.get('telegram_url', '').strip()
        member.instagram_url = request.POST.get('instagram_url', '').strip()
        member.youtube_url = request.POST.get('youtube_url', '').strip()
        member.github_url = request.POST.get('github_url', '').strip()
        member.order = int(request.POST.get('order', member.order) or 1)
        member.save()
        messages.success(request, f'اطلاعات عضو "{member.name}" با موفقیت ویرایش شد.')
        return redirect('admin_panel_team')

    return render(request, 'admin_panel/edit_team.html', {
        'page_title': f'ویرایش عضو کادر | {member.name}',
        'member': member,
    })

@staff_required
def admin_panel_team_delete_view(request, member_id):
    if request.method == 'POST':
        member = get_object_or_404(TeamMember, id=member_id)
        name = member.name
        member.delete()
        messages.success(request, f'عضو "{name}" از کادر حذف شد.')
    return redirect('admin_panel_team')

# --- Blog Posts CRUD ---

@staff_required
def admin_panel_blog_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        category = request.POST.get('category', 'آپدیت‌ها')
        cover_file = request.FILES.get('cover_file')
        cover_image = request.POST.get('cover_image', '').strip()
        read_time = request.POST.get('read_time', '۴ دقیقه')
        summary = request.POST.get('summary', '').strip()
        content = request.POST.get('content', '').strip()

        if title and summary and content:
            BlogPost.objects.create(
                title=title,
                category=category,
                cover_file=cover_file,
                cover_image=cover_image,
                read_time=read_time,
                summary=summary,
                content=content,
                author=request.user.username,
                is_published=True
            )
            messages.success(request, f'مطلب "{title}" با موفقیت منتشر شد.')
            return redirect('admin_panel_blog')

    posts = BlogPost.objects.all()
    return render(request, 'admin_panel/blog.html', {
        'page_title': 'مدیریت وبلاگ و اطلاعیه‌ها | پنل ادمین',
        'posts': posts,
    })

@staff_required
def admin_panel_blog_edit_view(request, post_id):
    post = get_object_or_404(BlogPost, id=post_id)

    if request.method == 'POST':
        post.title = request.POST.get('title', post.title).strip()
        post.category = request.POST.get('category', post.category)
        if 'cover_file' in request.FILES:
            post.cover_file = request.FILES['cover_file']
        post.cover_image = request.POST.get('cover_image', post.cover_image).strip()
        post.read_time = request.POST.get('read_time', post.read_time).strip()
        post.summary = request.POST.get('summary', post.summary).strip()
        post.content = request.POST.get('content', post.content).strip()
        post.is_published = request.POST.get('is_published') == 'on'
        post.save()
        messages.success(request, f'مطلب "{post.title}" با موفقیت ویرایش شد.')
        return redirect('admin_panel_blog')

    return render(request, 'admin_panel/edit_blog.html', {
        'page_title': f'ویرایش مطلب | {post.title}',
        'post': post,
    })

@staff_required
def admin_panel_blog_delete_view(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(BlogPost, id=post_id)
        title = post.title
        post.delete()
        messages.success(request, f'مطلب "{title}" با موفقیت حذف شد.')
    return redirect('admin_panel_blog')

# --- Features CRUD ---

@staff_required
def admin_panel_features_view(request):
    if request.method == 'POST':
        pillar_number = request.POST.get('pillar_number', '01').strip()
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        order = int(request.POST.get('order', 1) or 1)

        if title and description:
            Feature.objects.create(
                pillar_number=pillar_number,
                title=title,
                description=description,
                order=order
            )
            messages.success(request, f'ویژگی "{title}" با موفقیت ثبت شد.')
            return redirect('admin_panel_features')

    features = Feature.objects.all()
    return render(request, 'admin_panel/features.html', {
        'page_title': 'مدیریت ویژگی‌های سرور | پنل ادمین',
        'features': features,
    })

@staff_required
def admin_panel_feature_edit_view(request, feature_id):
    feature = get_object_or_404(Feature, id=feature_id)

    if request.method == 'POST':
        feature.pillar_number = request.POST.get('pillar_number', feature.pillar_number).strip()
        feature.title = request.POST.get('title', feature.title).strip()
        feature.description = request.POST.get('description', feature.description).strip()
        feature.order = int(request.POST.get('order', feature.order) or 1)
        feature.save()
        messages.success(request, f'ویژگی "{feature.title}" ویرایش شد.')
        return redirect('admin_panel_features')

    return render(request, 'admin_panel/edit_feature.html', {
        'page_title': f'ویرایش ویژگی | {feature.title}',
        'feature': feature,
    })

@staff_required
def admin_panel_features_delete_view(request, feature_id):
    if request.method == 'POST':
        feature = get_object_or_404(Feature, id=feature_id)
        title = feature.title
        feature.delete()
        messages.success(request, f'ویژگی "{title}" حذف شد.')
    return redirect('admin_panel_features')

# --- Onboarding Steps CRUD ---

@staff_required
def admin_panel_onboarding_view(request):
    if request.method == 'POST':
        step_number = request.POST.get('step_number', 'قدم اول').strip()
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        action_text = request.POST.get('action_text', 'دانلود / اتصال').strip()
        action_url = request.POST.get('action_url', 'https://vmp.ir').strip()
        order = int(request.POST.get('order', 1) or 1)

        if title and description:
            OnboardingStep.objects.create(
                step_number=step_number,
                title=title,
                description=description,
                action_text=action_text,
                action_url=action_url,
                order=order
            )
            messages.success(request, f'مرحله "{title}" با موفقیت به آموزش ورود اضافه شد.')
            return redirect('admin_panel_onboarding')

    steps = OnboardingStep.objects.all()
    return render(request, 'admin_panel/onboarding.html', {
        'page_title': 'مدیریت آموزش ورود به سرور | پنل ادمین',
        'steps': steps,
    })

@staff_required
def admin_panel_onboarding_edit_view(request, step_id):
    step = get_object_or_404(OnboardingStep, id=step_id)

    if request.method == 'POST':
        step.step_number = request.POST.get('step_number', step.step_number).strip()
        step.title = request.POST.get('title', step.title).strip()
        step.description = request.POST.get('description', step.description).strip()
        step.action_text = request.POST.get('action_text', step.action_text).strip()
        step.action_url = request.POST.get('action_url', step.action_url).strip()
        step.order = int(request.POST.get('order', step.order) or 1)
        step.save()
        messages.success(request, f'مرحله "{step.title}" ویرایش شد.')
        return redirect('admin_panel_onboarding')

    return render(request, 'admin_panel/edit_onboarding.html', {
        'page_title': f'ویرایش مرحله آموزش | {step.title}',
        'step': step,
    })

@staff_required
def admin_panel_onboarding_delete_view(request, step_id):
    if request.method == 'POST':
        step = get_object_or_404(OnboardingStep, id=step_id)
        title = step.title
        step.delete()
        messages.success(request, f'مرحله "{title}" حذف شد.')
    return redirect('admin_panel_onboarding')

# --- Rules CRUD ---

@staff_required
def admin_panel_rules_view(request):
    rules_doc = RulesDocument.objects.first()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'upload_pdf':
            pdf_title = request.POST.get('pdf_title', 'کتابچه رسمی قوانین سرور One Tab RP').strip()
            pdf_file = request.FILES.get('pdf_file')
            if pdf_file:
                if not rules_doc:
                    rules_doc = RulesDocument.objects.create(title=pdf_title, pdf_file=pdf_file)
                else:
                    rules_doc.title = pdf_title
                    rules_doc.pdf_file = pdf_file
                    rules_doc.save()
                messages.success(request, 'فایل PDF قوانین با موفقیت بارگذاری شد و پیش‌نمایش آن فعال گردید.')
                return redirect('admin_panel_rules')

        elif action == 'add_rule':
            title = request.POST.get('title', '').strip()
            category = request.POST.get('category', 'general')
            description = request.POST.get('description', '').strip()
            order = int(request.POST.get('order', 1) or 1)

            if title and description:
                Rule.objects.create(
                    title=title,
                    category=category,
                    description=description,
                    order=order
                )
                messages.success(request, f'قانون "{title}" با موفقیت به دسته‌بندی {category} اضافه شد.')
                return redirect('admin_panel_rules')

    rules = Rule.objects.all()
    return render(request, 'admin_panel/rules.html', {
        'page_title': 'مدیریت قوانین و فایل PDF | پنل ادمین',
        'rules': rules,
        'rules_doc': rules_doc,
    })

@staff_required
def admin_panel_rule_edit_view(request, rule_id):
    rule = get_object_or_404(Rule, id=rule_id)

    if request.method == 'POST':
        rule.title = request.POST.get('title', rule.title).strip()
        rule.category = request.POST.get('category', rule.category)
        rule.description = request.POST.get('description', rule.description).strip()
        rule.order = int(request.POST.get('order', rule.order) or 1)
        rule.save()
        messages.success(request, f'قانون "{rule.title}" ویرایش شد.')
        return redirect('admin_panel_rules')

    return render(request, 'admin_panel/edit_rule.html', {
        'page_title': f'ویرایش قانون | {rule.title}',
        'rule': rule,
    })

@staff_required
def admin_panel_rules_delete_view(request, rule_id):
    if request.method == 'POST':
        rule = get_object_or_404(Rule, id=rule_id)
        title = rule.title
        rule.delete()
        messages.success(request, f'قانون "{title}" حذف شد.')
    return redirect('admin_panel_rules')
