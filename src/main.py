import re
import json

# patterns i want to block before extracting anything
bad_patterns = [
    re.compile(r";\s*DROP\s+TABLE", re.IGNORECASE),
    re.compile(r"<script", re.IGNORECASE),
    re.compile(r"javascript:", re.IGNORECASE),
    re.compile(r"<iframe", re.IGNORECASE),
]

def is_safe(line):
    return not any(p.search(line) for p in bad_patterns)

def get_safe_lines(text):
    # skip lines that look dangerous, print them so we know what got blocked
    safe = []
    for line in text.splitlines():
        if is_safe(line):
            safe.append(line)
        else:
            print(f"blocked: {line[:60]}")
    return safe


email_re = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

def get_email_type(email):
    # check alumni and si first because they also end with alueducation.com
    if "@si.alueducation.com" in email:    
        return "alu_si"
    if "@alumni.alueducation.com" in email: 
        return "alu_alumni"
    if "@alueducation.com" in email:        
        return "alu_official"
    return "external"

def get_emails(lines):
    # set so we dont get duplicate emails
    found = set()
    for line in lines:
        matches = email_re.findall(line)
        for email in matches:
            found.add(email.lower())

    result = {"all": [], "alu_official": [], "alu_alumni": [], "alu_si": [], "external": []}
    for email in sorted(found):
        result["all"].append(email)
        result[get_email_type(email)].append(email)
    return result


url_re = re.compile(r"https?://[^\s]+")

def get_urls(lines):
    # strip punctuation that gets caught at the end of urls
    found = set()
    for line in lines:
        matches = url_re.findall(line)
        for url in matches:
            url = url.rstrip(".,;)>")
            found.add(url)
    return sorted(found)


phone_re = re.compile(r"\+?\d[\d\s\-().]{7,18}\d")

def get_phones(lines):
    # dates like 2024-03-15 match the phone pattern so we skip those
    found = set()
    for line in lines:
        matches = phone_re.findall(line)
        for phone in matches:
            phone = phone.strip()
            digit_count = sum(c.isdigit() for c in phone)
            if phone[:4].isdigit() and phone[4] == "-":
                continue
            if 7 <= digit_count <= 15:
                found.add(phone)
    return sorted(found)


card_re = re.compile(r"\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}")

def luhn_check(number):
    # validates the card number is real, fake ones like 9999999999999999 fail this
    digits = [int(c) for c in number if c.isdigit()]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d = d * 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def mask_number(number):
    # never show the full card number, only last 4 digits
    digits = number.replace(" ", "").replace("-", "")
    return "*" * 12 + digits[-4:]

def get_cards(lines):
    found = []
    seen = set()
    for line in lines:
        matches = card_re.findall(line)
        for card in matches:
            if luhn_check(card) and card not in seen:
                seen.add(card)
                found.append({"masked": mask_number(card), "luhn_valid": True})
    return found


def main():
    with open("input/raw-text.txt", "r") as f:
        raw = f.read()

    lines = get_safe_lines(raw)
    total = len(raw.splitlines())
    blocked = total - len(lines)
    print(f"\n{total} lines, {blocked} blocked, {len(lines)} clean\n")

    output = {
        "meta": {
            "total_lines": total,
            "blocked": blocked,
            "note": "card numbers are masked"
        },
        "emails": get_emails(lines),
        "urls":   get_urls(lines),
        "phones": get_phones(lines),
        "cards":  get_cards(lines),
    }

    with open("output/sample-output.json", "w") as f:
        json.dump(output, f, indent=2)

    print("saved to output/sample-output.json")


if __name__ == "__main__":
    main()