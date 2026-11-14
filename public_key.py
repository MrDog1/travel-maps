"""公開用の Google Maps キー（GOOGLE_MAPS_API_KEY_PUBLIC）と手元用キーを読む。値は表示しない。
読む順：環境変数 → Windows のユーザー環境変数（レジストリ）→ ~/.secrets/secrets.env（SECRETS_ENV_EXTRA で別の場所も足せる）。"""
import os

SECRET_FILES = [os.path.expanduser(r'~\.secrets\secrets.env')] +     [f for f in os.environ.get('SECRETS_ENV_EXTRA', '').split(os.pathsep) if f]


def read_key(name):
    v = os.environ.get(name, '').strip()
    if v:
        return v
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as h:
            v = str(winreg.QueryValueEx(h, name)[0]).strip()
            if v:
                return v
    except Exception:
        pass
    for f in SECRET_FILES:
        try:
            for line in open(f, encoding='utf-8'):
                if line.startswith(name + '='):
                    v = line.split('=', 1)[1].strip()
                    if v:
                        return v
        except OSError:
            pass
    return ''


def public_key():
    return read_key('GOOGLE_MAPS_API_KEY_PUBLIC')


def private_key():
    return read_key('GOOGLE_MAPS_API_KEY')
