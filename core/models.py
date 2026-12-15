from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class ServerStat(models.Model):
    server_name = models.CharField(max_length=100, default="One Tab Roleplay")
    online_players = models.PositiveIntegerField(default=342)
    max_players = models.PositiveIntegerField(default=500)
    ping_ms = models.PositiveIntegerField(default=18)
    uptime_percent = models.CharField(max_length=20, default="99.98%")
    is_online = models.BooleanField(default=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "وضعیت سرور"
        verbose_name_plural = "وضعیت سرورها"

    def __str__(self):
        return f"{self.server_name} ({self.online_players}/{self.max_players})"


class Streamer(models.Model):
    name = models.CharField(max_length=100)
    channel_url = models.URLField()
    platform = models.CharField(max_length=50, default="Aparat")
    category = models.CharField(max_length=100, default="VMP", help_text="دسته‌بندی یا نام بازی استریم (برای نمایش در لیست زنده باید VMP باشد)")
    avatar_url = models.URLField(blank=True, default="https://images.unsplash.com/photo-1566492031773-4f4e44671857?w=150&auto=format&fit=crop&q=80")
    avatar_file = models.FileField(upload_to='streamers/avatars/', blank=True, null=True, help_text="آپلود تصویر آواتار استریمر")
    thumbnail_url = models.URLField(blank=True, default="https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80")
    thumbnail_file = models.FileField(upload_to='streamers/thumbnails/', blank=True, null=True, help_text="آپلود تصویر بندانگشتی استریم")
    title = models.CharField(max_length=200)
    viewers = models.PositiveIntegerField(default=0)
    is_live = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_synced = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "استریمر"
        verbose_name_plural = "استریمرها"
        ordering = ['-viewers']

    def __str__(self):
        return f"{self.name} ({self.viewers} بیننده) - {self.category}"

    @property
    def is_vmp(self):
        cat = (self.category or '').strip().lower()
        title = (self.title or '').strip().lower()
        return cat == 'vmp' or 'vmp' in cat or 'vmp' in title

    @property
    def get_avatar_url(self):
        if self.avatar_file:
            return self.avatar_file.url
        return self.avatar_url or "https://images.unsplash.com/photo-1566492031773-4f4e44671857?w=150&auto=format&fit=crop&q=80"

    @property
    def get_thumbnail_url(self):
        if self.thumbnail_file:
            return self.thumbnail_file.url
        return self.thumbnail_url or "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80"


class Rule(models.Model):
    CATEGORY_CHOICES = [
        ('general', 'قوانین عمومی و پایه'),
        ('roleplay', 'قوانین تخصصی رول‌پلی'),
        ('crimes', 'قوانین جرایم، سرقت و گنگ‌ها'),
    ]
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='general')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "قانون"
        verbose_name_plural = "قوانین سرور"
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class RulesDocument(models.Model):
    title = models.CharField(max_length=200, default="کتابچه و منشور رسمی قوانین One Tab RP")
    pdf_file = models.FileField(upload_to='rules_pdf/', blank=True, null=True, help_text="آپلود فایل PDF قوانین سرور جهت نمایش پیش‌نمایش")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "فایل PDF قوانین"
        verbose_name_plural = "فایل‌های PDF قوانین"

    def __str__(self):
        return self.title


class Feature(models.Model):
    pillar_number = models.CharField(max_length=20, default="01", help_text="مثال: 01 یا PILLAR 01")
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "ویژگی فنی"
        verbose_name_plural = "ویژگی‌های فنی"
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.pillar_number} - {self.title}"


class OnboardingStep(models.Model):
    step_number = models.CharField(max_length=50, default="قدم اول")
    title = models.CharField(max_length=200)
    description = models.TextField()
    action_text = models.CharField(max_length=100, default="دانلود / اتصال")
    action_url = models.CharField(max_length=255, default="https://vmp.ir")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "مرحله آموزش ورود"
        verbose_name_plural = "مراحل آموزش ورود"
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.step_number}: {self.title}"


class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    avatar_url = models.URLField(blank=True, default="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80")
    avatar_file = models.FileField(upload_to='team/', blank=True, null=True, help_text="آپلود عکس آواتار عضو کادر")
    discord_url = models.CharField(max_length=255, blank=True, default="", help_text="لینک دیسکورد")
    telegram_url = models.CharField(max_length=255, blank=True, default="", help_text="لینک تلگرام")
    instagram_url = models.CharField(max_length=255, blank=True, default="", help_text="لینک اینستاگرام")
    youtube_url = models.CharField(max_length=255, blank=True, default="", help_text="لینک یوتیوب")
    github_url = models.CharField(max_length=255, blank=True, default="", help_text="لینک گیت‌هاب")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "عضو تیم"
        verbose_name_plural = "تیم One Tab"
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.name} - {self.role}"

    @property
    def get_avatar_url(self):
        if self.avatar_file:
            return self.avatar_file.url
        return self.avatar_url or "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=200&auto=format&fit=crop&q=80"


class BlogPost(models.Model):
    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique=True, allow_unicode=True)
    summary = models.TextField(help_text="خلاصه کوتاه برای کارت‌های مقاله")
    content = models.TextField(help_text="متن کامل مقاله / یادداشت تغییرات")
    author = models.CharField(max_length=100, default="تیم فنی One Tab")
    cover_image = models.URLField(blank=True, default="https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80")
    cover_file = models.FileField(upload_to='blog/', blank=True, null=True, help_text="آپلود تصویر کاور مقاله")
    category = models.CharField(max_length=100, default="آپدیت‌ها")
    read_time = models.CharField(max_length=30, default="۳ دقیقه")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "مطلب وبلاگ"
        verbose_name_plural = "مطالب و اطلاعیه‌ها"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def get_cover_url(self):
        if self.cover_file:
            return self.cover_file.url
        return self.cover_image or "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    contact_info = models.CharField(max_length=150, help_text="شماره یا آیدی دیسکورد/تلگرام")
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "پیام پشتیبانی"
        verbose_name_plural = "پیام‌های پشتیبانی"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name}: {self.subject}"


class VMPProfile(models.Model):
    STATUS_CHOICES = [
        ('linked', 'متصل شده و وایت‌لیست'),
        ('pending', 'در انتظار تایید اتصال'),
        ('unlinked', 'متصل نشده'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='vmp_profile')
    vmp_license = models.CharField(max_length=120, blank=True, null=True, help_text="لایسنس یا شناسه کلاینت VMP")
    character_name = models.CharField(max_length=100, blank=True, null=True, help_text="نام کاراکتر درون بازی")
    phone_number = models.CharField(max_length=50, blank=True, null=True, default="555-0142")
    cash = models.CharField(max_length=50, default="2,500,000 $")
    bank = models.CharField(max_length=50, default="48,000,000 $")
    job = models.CharField(max_length=100, default="شهروند آزاد")
    playtime_hours = models.PositiveIntegerField(default=124)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='unlinked')
    link_code = models.CharField(max_length=12, default="ONETAB-7821", help_text="کد اتصال درون بازی")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "پروفایل VMP کاربر"
        verbose_name_plural = "پروفایل‌های VMP"

    def __str__(self):
        return f"{self.user.username} ({self.character_name or 'بدون کاراکتر'})"


class Ticket(models.Model):
    CATEGORY_CHOICES = [
        ('media', 'درخواست رول مدیا / استریمر'),
        ('vmp', 'مشکل اتصال اکانت یا کلاینت VMP'),
        ('unban', 'درخواست بررسی محرومیت (آنبن)'),
        ('bug', 'گزارش باگ یا تخلف بازیکن'),
        ('general', 'پشتیبانی عمومی و اداری'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'عادی'),
        ('medium', 'متوسط'),
        ('urgent', 'فوری'),
    ]

    STATUS_CHOICES = [
        ('open', 'در انتظار بررسی'),
        ('answered', 'پاسخ داده شده'),
        ('closed', 'بسته شده'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets')
    title = models.CharField(max_length=200, help_text="موضوع تیکت")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='general')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "تیکت پشتیبانی"
        verbose_name_plural = "تیکت‌های درون‌سایت"
        ordering = ['-updated_at']

    def __str__(self):
        return f"#{self.id} {self.title} ({self.get_status_display()})"


class TicketMessage(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    is_staff = models.BooleanField(default=False)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "پیام تیکت"
        verbose_name_plural = "پیام‌های تیکت"
        ordering = ['created_at']

    def __str__(self):
        return f"Message by {self.sender.username} on Ticket #{self.ticket.id}"
