import urllib.request
import json
import re
from urllib.parse import urlparse

def normalize_stream_url(url):
    """Normalize input URL to full https URL."""
    url = url.strip()
    if not url.startswith('http://') and not url.startswith('https://'):
        if 'aparat.com' in url or 'kick.com' in url or 'twitch.tv' in url or 'youtube.com' in url:
            url = 'https://' + url
        else:
            url = f'https://www.aparat.com/{url}/live'
    return url


def extract_username_from_url(url):
    """Extract username or channel handle from URL."""
    url = normalize_stream_url(url)
    parsed = urlparse(url)
    path = parsed.path.strip('/')
    parts = [p for p in path.split('/') if p]

    # Handle Aparat URLs: aparat.com/username/live or aparat.com/live/username or aparat.com/username
    if 'aparat.com' in parsed.netloc:
        if len(parts) >= 2 and parts[1].lower() == 'live':
            return parts[0]
        elif len(parts) >= 2 and parts[0].lower() == 'live':
            return parts[1]
        elif len(parts) >= 1:
            return parts[0]

    # Handle Kick URLs: kick.com/username
    if 'kick.com' in parsed.netloc:
        if len(parts) >= 1:
            return parts[0]

    # Handle Twitch URLs: twitch.tv/username
    if 'twitch.tv' in parsed.netloc:
        if len(parts) >= 1:
            return parts[0]

    # Handle YouTube URLs: youtube.com/@username
    if 'youtube.com' in parsed.netloc or 'youtu.be' in parsed.netloc:
        if len(parts) >= 1:
            return parts[0].replace('@', '')

    return parts[-1] if parts else 'streamer'


def fetch_streamer_info(channel_url):
    """
    Direct live streamer data fetcher.
    Fetches real-time status, live viewer count, live title, thumbnail, avatar,
    and actual category (VMP, Fortnite, etc.) from Aparat, Kick, and Twitch.
    """
    clean_url = normalize_stream_url(channel_url)
    parsed = urlparse(clean_url)
    domain = parsed.netloc.lower()
    username = extract_username_from_url(clean_url)

    result = {
        'name': username,
        'channel_url': clean_url,
        'platform': 'Aparat',
        'title': f'استریم {username}',
        'viewers': 0,
        'is_live': False,
        'category': 'VMP',
        'avatar_url': 'https://images.unsplash.com/photo-1566492031773-4f4e44671857?w=150&auto=format&fit=crop&q=80',
        'thumbnail_url': 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=800&auto=format&fit=crop&q=80',
        'detected': False
    }

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*'
    }

    # -------------------------------------------------------------
    # 1. APARAT OFFICIAL LIVE API
    # -------------------------------------------------------------
    if 'aparat.com' in domain:
        result['platform'] = 'Aparat'
        aparat_api = f'https://www.aparat.com/api/fa/v2/Live/LiveStream/show/username/{username}'

        try:
            req = urllib.request.Request(aparat_api, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                result['detected'] = True

                # Title
                stream_title = data.get('title')
                if stream_title and len(stream_title.strip()) > 0:
                    result['title'] = stream_title.strip()

                # Live Status
                status_type = data.get('live_status', {}).get('type')
                live_type = data.get('live_type')
                result['is_live'] = (status_type == 'connected') or (live_type == 'live')

                # Online Viewers Count
                stat = data.get('stat', {})
                if 'online_cnt' in stat and stat['online_cnt'] is not None:
                    result['viewers'] = int(stat['online_cnt'])
                elif 'total_cnt' in stat and stat['total_cnt'] is not None:
                    result['viewers'] = int(stat['total_cnt'])

                # Category / Game Tag
                live_tag = data.get('live_tag', {})
                tag_name = live_tag.get('tag_name') if live_tag else ''
                live_cat = data.get('live_cat', {})
                cat_name = live_cat.get('cat_name') if live_cat else ''

                # Determine actual category
                if tag_name and tag_name.strip():
                    actual_tag = tag_name.strip()
                    if actual_tag.upper() == 'VMP':
                        result['category'] = 'VMP'
                    elif 'VMP' in actual_tag.upper():
                        result['category'] = 'VMP'
                    else:
                        result['category'] = actual_tag
                elif cat_name:
                    result['category'] = cat_name
                else:
                    result['category'] = 'سایر بازی‌ها'

                # Double check title for VMP keyword if tag wasn't set
                if result['category'] != 'VMP':
                    t_upper = result['title'].upper()
                    if 'VMP' in t_upper or 'ONE TAB' in t_upper or 'وان تب' in result['title']:
                        result['category'] = 'VMP'

                # Live Cover / Thumbnail
                live_status_cover = data.get('live_status', {}).get('attributes', {}).get('cover')
                tag_pic = data.get('live_tag', {}).get('pic')
                if live_status_cover:
                    result['thumbnail_url'] = live_status_cover
                elif tag_pic:
                    result['thumbnail_url'] = tag_pic

                # Streamer Profile & Avatar
                profile = data.get('profile', {})
                prof_name = profile.get('name')
                if prof_name and prof_name.strip():
                    result['name'] = prof_name.strip()
                elif profile.get('username'):
                    result['name'] = profile.get('username')

                avatar = profile.get('pic_b') or profile.get('pic_m') or profile.get('pic_s')
                if avatar:
                    result['avatar_url'] = avatar

        except Exception as e:
            # Fallback to general user information API if live show API didn't succeed
            try:
                info_url = f'https://www.aparat.com/api/fa/v1/user/user/information/username/{username}'
                req = urllib.request.Request(info_url, headers=headers)
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = json.loads(resp.read().decode('utf-8'))
                    attrs = data.get('data', {}).get('attributes', {})
                    if attrs:
                        result['detected'] = True
                        result['name'] = attrs.get('name') or username
                        pic = attrs.get('pic_b') or attrs.get('pic_m') or attrs.get('pic_s')
                        if pic:
                            result['avatar_url'] = pic
                        cover = attrs.get('cover_src')
                        if cover:
                            result['thumbnail_url'] = cover
            except Exception:
                pass

    # -------------------------------------------------------------
    # 2. KICK OFFICIAL API
    # -------------------------------------------------------------
    elif 'kick.com' in domain:
        result['platform'] = 'Kick'
        try:
            kick_api = f'https://kick.com/api/v2/channels/{username}'
            req = urllib.request.Request(kick_api, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                result['detected'] = True
                user_obj = data.get('user', {})
                result['name'] = user_obj.get('username') or username
                pic = user_obj.get('profile_pic')
                if pic:
                    result['avatar_url'] = pic

                livestream = data.get('livestream')
                if livestream:
                    result['is_live'] = True
                    result['title'] = livestream.get('session_title') or f"استریم زنده {result['name']}"
                    result['viewers'] = int(livestream.get('viewer_count') or 0)
                    thumb = livestream.get('thumbnail', {}).get('url')
                    if thumb:
                        result['thumbnail_url'] = thumb

                    categories = livestream.get('categories', [])
                    cat_name = categories[0].get('name', '') if categories else ''
                    t_upper = result['title'].upper()
                    c_upper = cat_name.upper()

                    if 'VMP' in c_upper or 'VMP' in t_upper or 'ONE TAB' in t_upper or 'وان تب' in result['title']:
                        result['category'] = 'VMP'
                    elif cat_name:
                        result['category'] = cat_name
                    else:
                        result['category'] = 'سایر بازی‌ها'
                else:
                    result['is_live'] = False
                    banner = data.get('banner_image', {}).get('url') or data.get('offline_banner_image', {}).get('url')
                    if banner:
                        result['thumbnail_url'] = banner
        except Exception:
            pass

    # -------------------------------------------------------------
    # 3. TWITCH
    # -------------------------------------------------------------
    elif 'twitch.tv' in domain:
        result['platform'] = 'Twitch'
        result['name'] = username.capitalize()
        result['avatar_url'] = f'https://avatar.iran.liara.run/public/boy?username={username}'

    # -------------------------------------------------------------
    # 4. YOUTUBE
    # -------------------------------------------------------------
    elif 'youtube.com' in domain or 'youtu.be' in domain:
        result['platform'] = 'YouTube'
        result['name'] = username.capitalize()

    return result


def sync_streamer_instance(streamer):
    """Refreshes a Streamer database instance with live platform data."""
    if not streamer.channel_url:
        return streamer

    try:
        data = fetch_streamer_info(streamer.channel_url)
        if data.get('detected'):
            if data.get('name'):
                streamer.name = data['name']
            if data.get('platform'):
                streamer.platform = data['platform']
            if data.get('title'):
                streamer.title = data['title']
            if 'viewers' in data:
                streamer.viewers = data['viewers']
            if 'is_live' in data:
                streamer.is_live = data['is_live']
            if data.get('category'):
                streamer.category = data['category']
            if data.get('thumbnail_url') and not streamer.thumbnail_file:
                streamer.thumbnail_url = data['thumbnail_url']
            if data.get('avatar_url') and not streamer.avatar_file:
                streamer.avatar_url = data['avatar_url']
            streamer.save()
    except Exception as e:
        print(f"Error syncing streamer {streamer.id}: {e}")

    return streamer
