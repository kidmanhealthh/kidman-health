import re, json, html

p = 'index.html'
raw = open(p, newline='').read()
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')


def sub1(pattern, new, regex=False):
    global s
    if regex:
        m = list(re.finditer(pattern, s, re.S))
        assert len(m) == 1, pattern
        s = s[:m[0].start()] + new + s[m[0].end():]
    else:
        assert s.count(pattern) == 1, pattern
        s = s.replace(pattern, new)


sec = s[s.find('id="faq"'):]
sec = sec[:sec.find('</section>')]
pairs = []
for m in re.finditer(r'<button class="faq-question"[^>]*>\s*(.*?)\s*<span>\+</span>\s*</button>\s*<div class="faq-answer">\s*(.*?)\s*</div>\s*</div>', sec, re.S):
    q = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip()
    a = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()
    a = re.sub(r'\s+([.,;:!?])', r'\1', a)
    pairs.append((q, a))
assert len(pairs) == 6, len(pairs)

areas = ['Thornbury', 'Northcote', 'Preston', 'Brunswick', 'Fairfield', 'Fitzroy North', 'Reservoir', 'Coburg']
graph = [
    {'@type': ['HealthAndBeautyBusiness', 'MedicalBusiness'], '@id': 'https://kidmanhealth.com/#business', 'name': 'Kidman Health', 'url': 'https://kidmanhealth.com', 'telephone': '+61432090766', 'email': 'jake@kidmanhealth.com',
     'description': "Mobile in-home remedial massage in Melbourne's inner north, including aged care massage for Support at Home and CHSP clients.",
     'medicalSpecialty': 'Massage Therapy',
     'address': {'@type': 'PostalAddress', 'addressLocality': 'Thornbury', 'addressRegion': 'VIC', 'addressCountry': 'AU'},
     'areaServed': [{'@type': 'City', 'name': a + ', Victoria'} for a in areas],
     'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'], 'opens': '08:00', 'closes': '18:00'}],
     'founder': {'@id': 'https://kidmanhealth.com/#jake'}},
    {'@type': 'Person', '@id': 'https://kidmanhealth.com/#jake', 'name': 'Jake Kidman', 'jobTitle': 'Remedial Massage Therapist', 'worksFor': {'@id': 'https://kidmanhealth.com/#business'},
     'hasCredential': [{'@type': 'EducationalOccupationalCredential', 'name': 'Diploma of Remedial Massage (HLT52021)'}, {'@type': 'EducationalOccupationalCredential', 'name': 'Bachelor of Health Sciences'}],
     'memberOf': {'@type': 'Organization', 'name': 'Australian Natural Therapists Association (ANTA)'}},
    {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]},
]
ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, indent=2, ensure_ascii=False)

sub1(r'<title>.*?</title>', '<title>In-Home &amp; Aged Care Remedial Massage Melbourne | Kidman Health</title>', True)
sub1(r'<meta name="description" content="[^"]*">', '<meta name="description" content="In-home remedial massage and aged care massage in Melbourne\'s inner north, including Thornbury, Northcote and Preston. Diploma-qualified. We come to you.">', True)
sub1(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="In-home remedial massage and aged care massage delivered to your home across Melbourne\'s inner north.">', True)
sub1(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + ld + '\n</script>', True)
li = '          <li><a href="/conditions.html">Conditions</a></li>'
sub1(li, li + '\n          <li><a href="/in-home-remedial-massage-melbourne.html">In-home remedial massage</a></li>\n          <li><a href="/aged-care-massage-melbourne.html">Aged care massage</a></li>')

open(p, 'w', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('edited index.html; FAQ items in schema:', len(pairs))
