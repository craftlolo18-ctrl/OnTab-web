import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ontab.settings')
import django
django.setup()

from django.contrib.auth.models import User
from core.models import ServerStat, Streamer, Rule, TeamMember, BlogPost, VMPProfile, Ticket, TicketMessage

def seed():
    print("Seeding One Tab database...")

    # 1. Superuser
    if not User.objects.filter(username='admin').exists():
        admin_user = User.objects.create_superuser('admin', 'admin@onetab.ir', 'admin123456')
        print("Created superuser 'admin' with password 'admin123456'")
    else:
        admin_user = User.objects.get(username='admin')

    # 2. Player User
    if not User.objects.filter(username='player').exists():
        player_user = User.objects.create_user('player', 'player@onetab.ir', 'player123456')
        print("Created player 'player' with password 'player123456'")
    else:
        player_user = User.objects.get(username='player')

    # 3. VMP Profile for player
    VMPProfile.objects.update_or_create(
        user=player_user,
        defaults={
            'vmp_license': 'vmp:1100001a4bc8f92',
            'character_name': 'Armin_Rad',
            'phone_number': '555-0142',
            'cash': '3,400,000 $',
            'bank': '62,500,000 $',
            'job': 'مکانیک ارشد / تیونینگ',
            'playtime_hours': 148,
            'status': 'linked',
            'link_code': 'ONETAB-9941'
        }
    )

    # 4. Server Stat
    ServerStat.objects.get_or_create(
        id=1,
        defaults={
            'server_name': 'One Tab Roleplay [100% Free]',
            'online_players': 342,
            'max_players': 500,
            'ping_ms': 18,
            'uptime_percent': '99.98%',
            'is_online': True
        }
    )

    # 5. Streamers
    streamers_data = [
        {
            'name': 'Meti',
            'channel_url': 'https://aparat.com',
            'platform': 'Aparat',
            'avatar_url': 'https://images.unsplash.com/photo-1566492031773-4f4e44671857?w=150&auto=format&fit=crop&q=80',
            'thumbnail_url': 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80',
            'title': 'گشت شبانه و عملیات پلیسی در شهر | One Tab RP',
            'viewers': 312,
            'is_live': True
        },
        {
            'name': 'Arash_Gamer',
            'channel_url': 'https://aparat.com',
            'platform': 'Aparat',
            'avatar_url': 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=150&auto=format&fit=crop&q=80',
            'thumbnail_url': 'https://images.unsplash.com/photo-1511512578047-dfb367046420?w=800&auto=format&fit=crop&q=80',
            'title': 'برنامه‌ریزی سرقت بزرگ از گاوصندوق مرکزی',
            'viewers': 225,
            'is_live': True
        },
        {
            'name': 'Pedi_RP',
            'channel_url': 'https://kick.com',
            'platform': 'Kick',
            'avatar_url': 'https://images.unsplash.com/photo-1570295999919-56ceb5ecca61?w=150&auto=format&fit=crop&q=80',
            'thumbnail_url': 'https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=800&auto=format&fit=crop&q=80',
            'title': 'تعمیرگاه اختصاصی و تیونینگ خودروهای خیابانی',
            'viewers': 160,
            'is_live': True
        }
    ]

    for s in streamers_data:
        Streamer.objects.update_or_create(name=s['name'], defaults=s)

    # 6. Rules
    rules_data = [
        {'category': 'general', 'title': 'احترام متقابل و پرهیز از بی‌احترامی OOC', 'description': 'توهین، فحاشی، نژادپرستی و بی‌احترامی به مقدسات یا اعضای جامعه در چت متنی، دیسکورد یا ویس سرور به طور قطع مشمول بن دائم خواهد بود.', 'order': 1},
        {'category': 'general', 'title': 'ممنوعیت استفاده از چیت و ابزارهای تقلب', 'description': 'استفاده از هرگونه ماد منو، اسپید هک، ایم‌بات یا اکسپلویت‌های بازی مجازات محرومیت دائمی بدون امکان تجدیدنظر دارد.', 'order': 2},
        {'category': 'general', 'title': 'گزارش باگ‌ها و عدم سوءاستفاده', 'description': 'کشف و سوءاستفاده از اشکالات بازی و باگ‌های اقتصادی جهت سودجویی تخلف است و باید سریعاً به ادمین‌ها تیکت شود.', 'order': 3},
        {'category': 'roleplay', 'title': 'قانون RDM (قتل بدون دلیل - Random Deathmatch)', 'description': 'حمله یا شلیک به سایر بازیکنان بدون دیالوگ مناسب قبلی و بدون پیشینه رول‌پلی منطقی تخلف قطعی RDM است.', 'order': 4},
        {'category': 'roleplay', 'title': 'قانون VDM (استفاده از خودرو به عنوان سلاح)', 'description': 'زیر گرفتن تعمدی افراد پیاده یا استفاده از ماشین به عنوان وسیله کشتار نقض صریح واقع‌گرایی است.', 'order': 5},
        {'category': 'roleplay', 'title': 'قانون NLR (قانون زندگی جدید - New Life Rule)', 'description': 'پس از مرگ و بیدار شدن در بیمارستان، کاراکتر شما باید رخدادهای منجر به مرگ و هویت عاملان آن را فراموش کند.', 'order': 6},
        {'category': 'roleplay', 'title': 'قانون Metagaming (اطلاعات خارج از رول‌پلی)', 'description': 'استفاده از اطلاعات استریم‌ها، چت دیسکورد یا صحبت‌های خصوصی OOC درون رول‌پلی ممنوع است.', 'order': 7},
        {'category': 'roleplay', 'title': 'قانون Powergaming (انجام کارهای غیرممکن)', 'description': 'انجام افعالی که در واقعیت فیزیکی امکان‌پذیر نیست یا تحمیل شرایط بدون اجازه دفاع به حریف خلاف قانون است.', 'order': 8},
        {'category': 'crimes', 'title': 'محدودیت تعداد گروگان‌ها و سقف تقاضا', 'description': 'در سرقت‌های بانکی و مغازه‌ای حداکثر ۳ گروگان مجاز است و برای آزادی هر گروگان سقف معینی از پول یا امکان فرار می‌توان تقاضا کرد.', 'order': 9},
        {'category': 'crimes', 'title': 'محدودیت سرقت در مناطق امن (Green Zones)', 'description': 'بیمارستان‌ها، ایستگاه‌های پلیس و مراکز اداری جزو مناطق امن هستند و هرگونه درگیری مسلحانه در آن‌ها قدغن است.', 'order': 10},
    ]

    for r in rules_data:
        Rule.objects.update_or_create(title=r['title'], defaults=r)

    # 7. Team Members
    team_data = [
        {'name': 'Hesam', 'role': 'بنیان‌گذار و مدیر کل سرور', 'avatar_url': 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80', 'order': 1},
        {'name': 'Sina', 'role': 'مدیر اجرایی و ارشد عملیات', 'avatar_url': 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=200&auto=format&fit=crop&q=80', 'order': 2},
        {'name': 'Abtin', 'role': 'سرپرست تیم ادمین‌ها', 'avatar_url': 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=200&auto=format&fit=crop&q=80', 'order': 3},
        {'name': 'Navid', 'role': 'توسعه‌دهنده ارشد فول‌استک و فریمورک', 'avatar_url': 'https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?w=200&auto=format&fit=crop&q=80', 'order': 4},
        {'name': 'Danial', 'role': 'مدیر زیرساخت، سرورها و امنیت شبکه', 'avatar_url': 'https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?w=200&auto=format&fit=crop&q=80', 'order': 5},
        {'name': 'Arian', 'role': 'طراح مدل‌های ۳D، مپ و خودروها', 'avatar_url': 'https://images.unsplash.com/photo-1519085360753-af0119f7cbe7?w=200&auto=format&fit=crop&q=80', 'order': 6},
    ]

    for t in team_data:
        TeamMember.objects.update_or_create(name=t['name'], defaults=t)

    # 8. Sample Tickets for Player
    t1, _ = Ticket.objects.get_or_create(
        user=player_user,
        title='درخواست رول استریمر آپارات و کیک',
        defaults={
            'category': 'media',
            'priority': 'medium',
            'status': 'answered'
        }
    )
    if not t1.messages.exists():
        TicketMessage.objects.create(
            ticket=t1,
            sender=player_user,
            is_staff=False,
            message='با سلام، من در پلتفرم آپارات و کیک استریم میکنم با حدود ۲۵۰ بیننده میانگین و مایلم رول رسمی مدیا One Tab را دریافت کنم.'
        )
        TicketMessage.objects.create(
            ticket=t1,
            sender=admin_user,
            is_staff=True,
            message='درود آرمین عزیز، کانال شما بررسی و تایید شد. رول استریمر در دیسکورد و نشانگر ویژه در سرور برای شما فعال گردید. به جمع تولیدکنندگان محتوای One Tab خوش آمدید!'
        )

    t2, _ = Ticket.objects.get_or_create(
        user=player_user,
        title='گزارش باگ جزئی در گاراژ شماره ۲ مرکز شهر',
        defaults={
            'category': 'bug',
            'priority': 'low',
            'status': 'open'
        }
    )
    if not t2.messages.exists():
        TicketMessage.objects.create(
            ticket=t2,
            sender=player_user,
            is_staff=False,
            message='سلام، هنگام پارک کردن خودروهای شاسی‌بلند در گاراژ شماره ۲، انیمیشن درب پارکینگ گاهی بسته نمی‌شود. مختصات در لاگ ثبت شده است.'
        )

    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed()
