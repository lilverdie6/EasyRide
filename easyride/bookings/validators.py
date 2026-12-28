import re


def normalize_malawi_phone(value):
    phone = re.sub(r'[\s()-]', '', value)
    if phone.startswith('0'):
        phone = f'+265{phone[1:]}'
    elif phone.startswith('265'):
        phone = f'+{phone}'
    if re.fullmatch(r'\+265[1-9]\d{8,9}', phone):
        return phone
    return None
