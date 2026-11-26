"""Copy tells as regular expressions, shared by fingerprint.py and copy_scan.py.

Every hit is a hint for the reviewer, not a finding: context decides
(a quoted review, a legal page or a real spec list is not slop).
Pattern IDs refer to references/patterns.md, family C.
"""
import re

# C01: marketing buzzwords
BUZZ_EN = re.compile(
    r"\b(seamless(ly)?|supercharge[sd]?|unlock(s|ing)?|empower(s|ing)?|streamline[sd]?|cutting-edge|next-gen(eration)?"
    r"|revolutioni[sz]e[sd]?|game-?changer|effortless(ly)?|all-in-one|blazing(ly)? fast|leverage|elevate[sd]?|reimagine[sd]?"
    r"|transform your|built for the future|at scale|frictionless|turbocharge|10x your)\b", re.I)
BUZZ_RU = re.compile(
    r"(раскро\w+ (ваш\w* )?потенциал|на новый уровень|всё в одном|все в одном|бесшовн\w+|революционн\w+|инновационн\w+"
    r"|эффективн\w+ решени\w+|без лишних усилий|прокача\w+|вывед\w+ (ваш\w* )?бизнес|умн\w+ решени\w+"
    r"|в один клик|за пару кликов|всего за несколько (минут|кликов))", re.I)

# C03: theater framing
THEATER = re.compile(
    r"(not just an? [\w-]+[,—–-]+ it'?s|isn'?t just|more than just|не просто [\w-]+\s*[—–-]+\s*(это|а)|это не просто"
    r"|больше,? чем просто|нечто большее)", re.I)

# C12: AI phrasebook (stock phrases models reach for when the brief has no facts)
PHRASEBOOK_RU = re.compile(
    r"(в современном мире|в мире,? где|в эпоху \w+|в условиях (современн|постоянн)\w*"
    r"|мы понимаем,? (как|что|насколько)|мы знаем,? как|мы верим,? что|мы ценим"
    r"|комплексн\w+ подход\w*|индивидуальн\w+ подход\w*|играет ключев\w+ рол\w+|ключев\w+ рол\w+"
    r"|погрузит\w*\s+в|откройте для себя|станет (вашим )?надёжн\w+|надёжн\w+ партн[её]р\w*"
    r"|команд\w+ (опытных )?профессионалов|высококвалифицированн\w+ специалист\w+"
    r"|широк\w+ спектр\w*|полн\w+ спектр\w*|оптимальн\w+ решени\w+|современн\w+ технологи\w+"
    r"|не имеет аналогов|уникальн\w+ возможност\w+|внимани\w+ к деталям|с заботой о (вас|каждом)"
    r"|превзо\w+ (ваши )?ожидани\w+|идеальн\w+ (выбор|решени\w+)|без компромиссов|ваш успех"
    r"|легко и просто|просто и удобно|быстро и удобно|удобно и быстро|быстро и качественно"
    r"|давайте (создадим|начн[её]м|обсудим|вместе)|путь к успеху)", re.I)
PHRASEBOOK_EN = re.compile(
    r"\b(in today'?s (fast-paced|digital|ever-changing|competitive) (world|landscape)|ever-evolving|delve[sd]? into|tapestry"
    r"|tailored (to|solutions?|experiences?)|robust|unleash(es|ing)?|harness(es|ing)? the power|navigat\w+ the (complex|world)"
    r"|in the realm of|embark on|look no further|whether you'?re an?|we understand (that|how)|peace of mind"
    r"|take (your|it) \w+ to the next level|designed with you in mind|best-in-class|world-class|state-of-the-art"
    r"|dive (in|into)|stands? as a testament|a testament to|crafted with care|your (trusted|reliable) partner"
    r"|we believe (that|in)|it'?s time to|say goodbye to|say hello to)\b", re.I)

# C13: question headings (applied to headings only)
QUESTION_HEADING = re.compile(r"\?\s*$")
STOCK_QUESTION = re.compile(
    r"^(почему (выбирают|мы|нас|именно)|зачем|готовы (начать|обсудить|к)|остались вопросы|как это работает"
    r"|why (choose|us|we)|ready to|how it works|what makes us|still have questions|looking for)", re.I)

# C14: praise-adjective triplets
_ADJ_RU = r"[а-яё]+(?:ый|ий|ой|ая|яя|ое|ее|ые|ие)"
ADJ_TRIPLET_RU = re.compile(rf"\b({_ADJ_RU}),\s+({_ADJ_RU})\s*(?:,\s*|\s+и\s+|,\s*и\s+)({_ADJ_RU})\b", re.I)
_ADJ_EN = (r"(?:fast|faster|simple|simpler|secure|reliable|powerful|intuitive|flexible|scalable|beautiful|easy|modern|smart"
           r"|affordable|transparent|seamless|efficient|elegant|lightweight|private|accessible|delightful|effortless)")
ADJ_TRIPLET_EN = re.compile(rf"\b{_ADJ_EN},\s+{_ADJ_EN},?\s+(?:and|&)\s+{_ADJ_EN}\b", re.I)

# C15: antithesis slogans (applied to headings and short lines only)
ANTITHESIS = re.compile(
    r"(^|\s)(меньше\s+[\w\s]{2,30}[—–,-]+\s*больше|больше\s+[\w\s]{2,30}[—–,-]+\s*меньше"
    r"|less\s+[\w\s]{2,30}[,.—–-]+\s*more|more\s+[\w\s]{2,30}[,.—–-]+\s*less"
    r"|^не\s+[\w\s]{2,30},\s*а\s+|^[\w\s]{2,30},\s+not\s+[\w\s]{2,30}\.?$)", re.I)


def find_all(rx, text, limit=12):
    """Distinct lowercased matches of rx in text, most frequent first."""
    from collections import Counter
    c = Counter(m.group(0).strip().lower() for m in rx.finditer(text))
    return [w for w, _ in c.most_common(limit)]
