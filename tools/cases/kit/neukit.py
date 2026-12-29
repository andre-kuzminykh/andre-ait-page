#!/usr/bin/env python3
"""Кейсы без привязки к России (FR-SITE302; владелец 12.12: «никаких Wildberries и озон не должно быть, каких русских сервисов и
прочего… остальные нюансы сделать интересными»). Сервисы — общими словами («маркетплейс», «CRM», «учётная система»), законы,
ведомства, города и праздники — тоже; Telegram остаётся.
  python3 neukit.py show <подсегмент>        — по кейсу: заголовок, бизнес, все строки с находками (адрес | ru | en), нюанс и задание
  python3 neukit.py full <кейс>               — все тексты кейса с адресами (контекст для нюанса)
  python3 neukit.py apply <подсегмент> <правки.json>  — внести правки в слои сайта (num, en, flow, nuance) этого подсегмента
  python3 neukit.py lint <подсегмент> […]     — находки, правила схемы, нюансы, длины; без аргументов — все
Правки — JSON-список [кейс, адрес, язык, старое, новое]: старое — кусок текста (ровно одно вхождение) или "*" — заменить целиком.
Правила — BRIEF-neutral.md рядом.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC = os.environ.get('CASES_SRC') or os.path.join(os.path.dirname(ROOT), 'andre-ai-cases', 'facts')
LAYER = os.path.join(ROOT, 'tools', 'cases')
WORK = os.environ.get('NEUKIT_WORK') or os.path.join(HERE, 'work')   # todo.json — задание ведущего (в .gitignore)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_cases as B  # noqa: E402
import build_case_flows as BF  # noqa: E402
import case_layers  # noqa: E402
import nukit as NK  # noqa: E402

CYR = re.compile('[А-Яа-яЁё]')
_W = r'(?<![А-Яа-яЁёA-Za-z0-9])'
_E = r'(?![А-Яа-яЁёA-Za-z0-9])'


def _rx(parts):
    return re.compile('|'.join('(?:%s)' % p for p in parts))


# Русские сервисы, ведомства, законы, российские документы и реестры, города, праздники. Латиница в русском тексте ловится
# отдельно (LAT_OK) — любое латинское слово, кроме общих терминов, считается названием сервиса.
HARD_RU = _rx([
    r'Озон', r'Яндекс', r'Мегамаркет', r'Ламод', r'Авито', r'ЦИАН', _W + r'Циан', r'Домклик|ДомКлик', _W + r'Юл[аеуы]' + _E,
    _W + r'Дром' + _E, r'Авто\.ру', r'Профи\.ру', r'Самокат', r'ВкусВилл', r'Пят[её]рочк', r'Перекр[её]ст[ко]', r'Алиэкспресс',
    _W + r'1\s?[СсCc]' + _E, r'[Аа]моCRM|амо\s?СРМ', r'Битрикс', r'Мегаплан', r'Планфикс|ПланФикс', r'Мой\s?Склад|МойСклад', r'Эвотор',
    r'Айко', r'Контур', _W + r'СБИС', r'Диадок', r'Тензор', _W + r'Эльб[аеуы]' + _E, r'Мо[её]\s?[Дд]ело', r'Финолог', r'ПланФакт',
    r'Мегафон|Билайн|Теле2|' + _W + r'МТС' + _E, r'ВКонтакт|Вконтакт', _W + r'ВК' + _E, _W + r'Дзен', r'Одноклассник',
    r'Сбер', r'Тинькофф', r'Т-Банк|Т‑Банк|Т-Бизнес', r'Альфа-?[Бб]анк|Альфа-Авто', _W + r'ВТБ', r'Газпромбанк', r'Модульбанк', r'Точка Банк|банк Точка',
    r'ЮКасс', r'ЮМани', r'Робокасс', _W + r'СБП' + _E, r'Хедхантер', r'Работа\.ру', _W + r'Хабр', r'Хантфлоу',
    r'СДЭК', r'Почт\w* России', _W + r'ПЭК' + _E, r'Деловы\w* [Лл]ини', r'Достависта', r'Пикпоинт', r'2\s?ГИС', r'Отзовик', r'Фламп',
    r'ПроДокторов|Продокторов', r'Эксел', r'Гугл', r'Инстаграм', r'Ютуб', r'Тикток|ТикТок', r'Вотсап|Ватсап', r'Вайбер', r'Тильд',
    r'Гигачат|ГигаЧат', _W + r'Алис[аеуыой]' + _E, r'Госуслуг', r'Мой налог', r'Суточно', r'Телемост', r'Консультант\s?Плюс|Консультант\+|«Консультант', r'Гарант' + _E,
    r'Островок', r'Продамус', r'Ярмарк\w* [Мм]астеров', r'Армтек', r'Шате', r'Вебмастер', r'Вордстат', r'Коледино', r'Автотек',
    r'Афиш[аеиу]' + _E, _W + r'Купер' + _E, r'Альта-ГТД', r'Сбербанк-АСТ', r'РТС-тендер', r'Сферум', r'Дневник\.ру', r'Учи\.ру', r'Антиплагиат',
    # строчными и в косвенных падежах — так их набирают в поиске (фразы tools/cases/q, FR-SITE357)
    r'авито', r'яндекс', r'инстаграм', r'эксел', r'гугл', r'ватсап|вотсап', r'[Вв]айлдберр', _W + r'(?:Мо[йяюе]|Моего|Моему|Моём)\s?[Сс]клад[аеу]?', r'Островк',
    r'Альфа\s?(?:CRM|СРМ)', r'[Чч]естн\w+ [Зз]нак', r'(?:на|с|из) Профи' + _E, r'Альбато|Кворк', r'[Мм]еркури', r'[Мм]инсельхоз', r'[Бб]ракераж', r'[Гг]игиеническ\w+ аттестац', r'[Жж]енск\w+ день',
    r'ВетИС|Хорриот', r'Агбис', r'Гранд-?Смет|ГРАНД-?Смет', r'Базис-?Мебельщик', r'КОМПАС', r'ЛОЦМАН', r'ТестИТ', r'[Гг]азел',
    _W + r'(?:в|из|с) (?:Директ|Метрик)', _W + r'(?:в|из) Консультант[ае]' + _E, r'[Жж]илинспекц', r'[Фф]инуполномоч', r'[Кк]артотек\w+ арбитражн', r'[Тт]ехрегламент',
    r'«Зерно»', r'«Правосудие»', r'Мой арбитр', r'Федресурс', r'Росфинмониторинг', r'Минпромторг', r'Минцифры', r'Роспатент',
    r'Росздравнадзор', r'Роспотребнадзор', r'Роскомнадзор', r'Росреестр', r'Рособрнадзор', r'Ростехнадзор', r'Россельхознадзор',
    r'Росприроднадзор', r'Росаккредитац', r'Росстат', r'Минздрав', r'Минобр', r'Минтруд', r'Минфин', r'Центробанк|Банк\w* России',
    r'Пенсионн\w* фонд|Соцфонд|Социальн\w* фонд', r'Трудов\w* кодекс', r'Гражданск\w* кодекс', r'Налогов\w* кодекс', r'материнск\w* капитал|маткапитал',
    r'Фонд\w* кино', r'Платон' + _E, r'отечественн', r'импортозамещ',
    # российские аббревиатуры: реестры, формы, госсистемы, ведомства, законы
    *[_W + a + _E for a in (
        'ФЗ', 'ТК', 'ГК', 'НК', 'РФ', 'ФАС', 'ЦБ', 'ГИБДД', 'ГАИ', 'МВД', 'ФСС', 'СФР', 'ПФР', 'ЕГИСЗ', 'ОМС', 'ДМС', 'МФЦ', 'СНИЛС', 'ИНН',
        'ОГРН', 'ОГРНИП', 'БИК', 'ГОСТ\\w*', 'СанПиН\\w*', 'ОСАГО', 'КАСКО', 'ПТС', 'СТС', 'УСН', 'ОСНО', 'ЕНВД', 'НПД', 'НДФЛ', 'ЕНС', 'УПД', 'УКД',
        'ТТН', 'ЭТрН', 'КЭП', 'ОФД', 'ККТ', 'МЧС', 'ФТС', 'ЕИС', 'ЕСИА', 'ЕФРСБ', 'ЕГАИС', 'ФГИС', 'ФНС', 'ЕГРН', 'ЕГРЮЛ', 'ЕГРИП', 'ЕГЭ', 'ОГЭ',
        'ВПР', 'ФСТЭК', 'ВСД', 'ФССП', 'СДИЗ', 'МДЛП', 'ЖНВЛП', 'ГРЛС', 'ФГОС', 'МЧД', 'ДДУ', 'ФИПС', 'ФИПИ', 'ОРД', 'ЕФС-1', 'РЭМД', 'ФРМР',
        'НМО', 'ГЖИ', 'ФРДО', 'ФИС', 'ГИА', 'СЭДО', 'ЗУП', 'УНФ', 'ТОИР', 'УАТ', 'УПП', 'ПРОФ', 'ЦФТ', 'ЗСК', 'СПАРК', 'КС-2', 'КС-3', 'ЭСМ-7',
        'АОСР', 'ГПЗУ', 'ПЗЗ', 'ФИАС', 'ГАР', 'ЕЛС', 'СМЭВ', 'МВК', 'ГИР', 'НБКИ', 'РСА', 'ГАС', 'КАД', 'ЕАИС', 'ГТО', 'ЕАС', 'ЕЭК', 'ЕАЭС',
        'ФСА', 'ФСО', 'ОКПД2?', 'НМЦК', 'НАКС', 'ЭПБ', 'ОПО', 'НВОС', '2-ТП', 'ЕДДС', 'ГТД', 'УТМ', 'РСХН', 'БДУ', 'ГЛОНАСС', 'Б17', 'ГИС ЖКХ', 'ГИС ГМП',
        'ЕГИС', 'СНТ', 'КФХ', 'ЕГРЮЛ')],
    # страна, города, регионы, праздники
    r'Росси[ияюей]', r'[Рр]оссийск', r'Москв', r'[Мм]осковск', r'Подмосков', r'Петербург', _W + r'СПб', _W + r'Питер' + _E, _W + r'Казан[ьи]' + _E,
    r'Новосибирск', r'Екатеринбург', r'Краснодар', _W + r'Сочи' + _E, r'Нижн\w* Новгород', r'Ростов', _W + r'Самар[аеуы]' + _E, _W + r'Уф[аеуы]' + _E,
    r'Челябинск', _W + r'Перм[ьи]' + _E, r'Воронеж', r'Владивосток', r'Калининград', r'Тюмен', r'Красноярск', _W + r'Омск', r'Иркутск', r'Хабаровск',
    r'Якутск', r'Мурманск', r'Ярославл', _W + r'Тул[аеуы]' + _E, _W + r'Крым', r'Сибир', _W + r'Урал', r'Дальн\w* Восток', r'Кавказ', _W + r'Татарстан',
    r'Башкир', r'Дагестан', r'Карели', r'8 [Мм]арта', r'23 [Фф]евраля', r'Масленниц|Масленица', r'День знаний', r'День Победы', r'9 [Мм]ая',
])
# латиница в русском тексте: общие термины и обозначения, остальное — названия сервисов (их — общими словами)
LAT_OK = set('''Telegram CRM ERP WMS TMS PMS DMS VIN API PDF SLA EDI SMM PR HR SPA IP BI SMS SEO B2B B2C MCC GPS PIM QR IT UX UI RGB RFP
CAPA PLM SCADA OTIF NPS QMS SIM eSIM PDU SSL OEE MES IMEI PACS SIEM VIP PDM CMR SaaS CI UTM Email E-mail CMS EDR Wi-Fi CPA DIY GMP LMS DCIM
TV HSK BPO NDA VPN VPS SQL XBRL MedDRA Python No-code No Frost E-commerce EdTech FMCG Performance Digital Push Service Desk Secure
D A B C L M S XL XS B1 B2 C1 C2 A1 A2 KPI ID OCR LIS MIS EDMS SKU POS HACCP AI MS PL Markdown Smart Seller Z I II III IV V pH Yulia Iuliia
JSON XML CSV HTML URL'''.split())
LAT_BAD_LOWER = re.compile(r'^(?:iiko|erid|n8n|amocrm|hh|ozon|wildberries|yclients)', re.I)
LAT = re.compile(r'[A-Za-z][A-Za-z0-9_]*(?:[.\-][A-Za-z0-9_]+)*')
HARD_EN = _rx([
    r'Wildberries', _W + r'WB' + _E, r'Ozon', r'Yandex', r'Megamarket', r'Lamoda', r'Avito', r'CIAN|Cian' + _E, r'Domclick|DomClick', _W + r'Youla',
    _W + r'Drom' + _E, r'Auto\.ru', r'Profi\.ru', r'Samokat', r'VkusVill', r'Pyaterochka', r'Perekrestok', r'Kuper' + _E, r'AliExpress', r'Amazon',
    _W + r'1\s?C' + _E, r'amo\s?CRM', r'Bitrix', r'Megaplan', r'Planfix', r'MoySklad|MySklad|My Warehouse|MoyKlass', r'Evotor', r'iiko', r'r_keeper|R-Keeper',
    r'YCLIENTS|Yclients', r'Kontur', _W + r'SBIS', r'Diadoc|Diadok', r'Tensor' + _E, _W + r'Elba' + _E, r'Megafon|MegaFon|Beeline|' + _W + r'MTS' + _E,
    _W + r'VK' + _E, r'VKontakte', r'Dzen', r'Rutube|RuTube', r'Odnoklassniki', r'Sber', r'Tinkoff', r'T-Bank|T‑Bank', r'Alfa-?Bank|Alfa Bank|Alfa-Auto',
    _W + r'VTB', r'Gazprombank', r'Modulbank', r'Tochka', r'YooKassa|YooMoney', r'Robokassa', _W + r'SBP' + _E, r'hh\.ru|HeadHunter', r'SuperJob', _W + r'Habr',
    r'Huntflow', r'CDEK|SDEK', r'Russian Post', r'Boxberry', _W + r'PEK' + _E, r'Delovye', r'Dostavista', r'PickPoint', r'2\s?GIS', r'Otzovik', r'Flamp',
    r'ProDoctorov', r'GigaChat', _W + r'Alice' + _E, r'Gosuslugi|State Services', r'My Tax', r'Sutochno', r'Telemost', r'Consultant\s?Plus', r'Garant' + _E,
    r'Ostrovok', r'Prodamus', r'Livemaster', r'Armtek', r'Shate', r'Wordstat', r'Koledino', r'Avtoteka', r'Afisha', r'Alta-GTD', r'Sferum', r'Antiplagiat',
    r'VetIS|Horriot|Khorriot', r'Agbis', r'Grand-?Smeta|GRAND', r'Bazis', r'KOMPAS', r'LOTSMAN', r'Gazel', r'Arbitr' + _E, r'Fedresurs', r'Rosfinmonitoring',
    r'Minpromtorg', r'Mintsifry', r'Rospatent', r'Roszdravnadzor', r'Rospotrebnadzor', r'Roskomnadzor', r'Rosreestr', r'Rosobrnadzor', r'Rostekhnadzor',
    r'Rosselkhoznadzor', r'Rosprirodnadzor', r'Rosaccreditation|Rosakkreditatsiya', r'Rosstat', r'Central Bank', r'Bank of Russia', r'Ministry of', r'Pension Fund',
    r'Social Fund', r'Labou?r Code', r'Civil Code', r'Tax Code', r'maternity capital', r'Film Fund', r'Platon' + _E, r'traffic police', r'Federal', r'Unified State',
    r'Unified Register', r'Mercury' + _E, r'Chestny|Honest Sign|Honest Mark|ZNAK',
    *[_W + a + _E for a in (
        'FZ', 'FAS', 'GIBDD', 'MVD', 'FSS', 'SFR', 'PFR', 'EGISZ', 'OMS', 'VHI', 'MFC', 'SNILS', 'INN', 'OGRN', 'BIC', 'GOST', 'SanPiN', 'OSAGO',
        'KASKO', 'CASCO', 'PTS', 'STS', 'USN', 'OSNO', 'NPD', 'NDFL', 'ENS', 'UPD', 'UKD', 'TTN', 'ETrN', 'KEP', 'OFD', 'KKT', 'EMERCOM', 'FCS', 'EIS',
        'ESIA', 'EFRSB', 'EGAIS', 'FGIS', 'FNS', 'FTS', 'EGRN', 'USRN', 'EGRUL', 'USRLE', 'EGRIP', 'EGE', 'USE', 'OGE', 'VPR', 'FSTEC', 'VSDs?', 'FSSP',
        'SDIZ', 'MDLP', 'ZhNVLP', 'VED', 'GRLS', 'FGOS', 'MCHD', 'DDU', 'FIPS', 'FIPI', 'ORD', 'EFS-1', 'REMD', 'FRMR', 'NMO', 'GZhI', 'FRDO', 'FIS',
        'GIA', 'SEDO', 'ZUP', 'UNF', 'TOIR', 'UAT', 'UPP', 'PROF', 'CFT', 'ZSK', 'SPARK', 'KS-2', 'KS-3', 'ESM-7', 'AOSR', 'GPZU', 'PZZ', 'FIAS',
        'GAR', 'ELS', 'SMEV', 'MVK', 'GIR', 'NBKI', 'RSA', 'GAS', 'KAD', 'EAIS', 'GTO', 'EAC', 'EEC', 'EAEU', 'FSA', 'OKPD2?', 'NMTsK', 'NAKS',
        'EPB', 'OPO', 'NVOS', '2-TP', 'EDDS', 'GTD', 'RSKhN', 'BDU', 'GLONASS', 'B17', 'SNT', 'KFKh', 'SPb')],
    r'Russia', r'Moscow', r'Petersburg', r'Kazan', r'Novosibirsk', r'Yekaterinburg|Ekaterinburg', r'Krasnodar', r'Sochi', r'Nizhny', r'Rostov', r'Samara',
    _W + r'Ufa' + _E, r'Chelyabinsk', _W + r'Perm' + _E, r'Voronezh', r'Vladivostok', r'Kaliningrad', r'Tyumen', r'Krasnoyarsk', _W + r'Omsk', r'Irkutsk',
    r'Khabarovsk', r'Yakutsk', r'Murmansk', r'Yaroslavl', _W + r'Tula' + _E, r'Crimea', r'Siberia', r'Urals?' + _E, r'Far East', r'Caucasus', r'Tatarstan',
    r'Bashkir', r'Dagestan', r'Karelia', r'March 8|8 March|Women.s Day', r'Defender', r'Maslenitsa|Shrovetide', r'Knowledge Day', r'Victory Day',
    r'May 9|9 May', r'[Ii]mport substitution', r'Russian-made', r'Metrica', r'Alfa ?CRM', r'[Hh]ousing inspectorate', r'[Gg]rain registry',
])
# суммы в английском — в долларах (владелец 12.12: «EN — в долларах»); переводит ведущий одним проходом, агентам не трогать
MONEY_EN = re.compile(r'₽|\broubles?\b|\brubles?\b|\bRUB\b')
# латинские названия, которые встречались в русских текстах, — в английских те же
EN_BRANDS = set('''Excel Ozon Wildberries YCLIENTS Kassa GetCourse Figma Word ATI.SU IDENT Vetmanager Bnovo Jira GitLab SAP Usedesk Unisender
InSales DIKIDI YouTrack Tilda U-ON.Travel U-ON GitHub ClickHouse Kwork TGStat Behance Lightroom Naumen Wialon RuStore Confluence n8n Profitbase
Adobe Pinterest TravelLine Moodle DataLens kad.arbitr.ru Google QUIK Steam draw.io Tourvisor Okdesk Unity WeChat SMMplanner ArchiCAD
B2B-Center Zabbix LANBilling Bizon365 sudact.ru Albato iSpring Diasoft Spider YouGile Illustrator Mango WordPress Emex Poster UDS MPStats
MPSTATS PRO100 NVD FL.ru Kaiten TestIT Kinescope After Effects Office PageSpeed Laximo Quick Resto BILLmanager Roistat AppMetrica Priva
InDesign RS-Bank Omnidesk eLibrary Pilot-ICE Shelter LiveDune YouTube DaVinci Resolve Animate Insights RemOnline Posiflora SketchUp
MaxPatrol KUMA Kaspersky Grafana Kubernetes Popsters Poizon Telega.in Swagger Playwright iOS Android App Store Screaming Frog Ticketland
Renga mos.ru Land Cruiser Hollihop Acrobat Console Mindbox Lamoda CloudPayments Wazzup Instagram Facebook TikTok WhatsApp Viber Slack
Notion Zoom Skype Trello Miro Salesforce HubSpot Shopify Microsoft Outlook Gmail Mail.ru Windows Apple iPhone ChatGPT OpenAI YandexGPT
Play Analytics Ads Project PowerPoint Teams Dropbox Canva Photoshop AutoCAD Revit Bitrix24 Kontur.Diadoc Kontur.Focus Kontur.Extern'''.split())
# куски двойных названий — обычные слова: из-за «After Effects» проверка до 29.12 не пускала ни одной фразы, начатой с “After…”, и тексты её обходили
EN_BRANDS -= set('After Effects Office Quick Play Console Project Screaming Frog Land App Store Animate Insights Analytics Ads Poster Spider Shelter Teams Resolve Mango'.split())
EN_BRAND2 = re.compile(r'After Effects|App Store|Google Play|Play Console|Land Cruiser|Screaming Frog|Quick Resto|Adobe Animate|(?:Microsoft|MS) (?:Project|Office|Teams)|DaVinci')
SOFT = _rx([r'самозанят', _W + r'ИП' + _E, _W + r'ООО' + _E, _W + r'ПАО' + _E, _W + r'КПП' + _E, _W + r'АПК' + _E, _W + r'ГПК' + _E, _W + r'ТСЖ' + _E,
            r'майск\w* праздник', r'1 сентября', r'федеральн', r'self-employed', r'sole proprietor', _W + r'LLC' + _E, r'May holidays',
            r'September 1|1 September', r'[Ff]ederal', r'санкци', r'sanction', r'domestic'])
# Местное (FR-SITE357, владелец 29.12: «ничего про русское, обобщены инструменты»): то, что есть только в одной стране — формы компаний, бумаги,
# порядки, — и рядом, чем это сказать. Таблица с примерами — BRIEF-real.md.
LOCAL = {
    'ru': [(r'самозанят', 'фрилансер, мастер, исполнитель'), (r'физлиц|юрлиц|(?:физическ|юридическ)\w+ лиц', 'частный клиент; компания'),
           (r'упрощ[её]нн\w+ (?:налог|систем|режим)|упрощ[её]нк', 'налог'), (r'сч[её]т\w*-фактур', 'счёт'), (r'закрывающ\w+ (?:документ|бумаг|пакет)', 'счёт и отчёт о работе'), (r'[Пп]ервичк|[Пп]ервичн\w+ (?:документ|бумаг)', 'документы, счета и чеки'), (r'исполнительн\w+ лист', 'решение суда о долге'), (r'госаккредитац', 'аккредитация'),
           (r'медкнижк|санкнижк|медицинск\w+ книжк', 'допуск к работе с продуктами'), (r'путев\w+ лист', 'маршрутный лист'), (r'предрейсов', 'проверка перед рейсом'),
           (r'трудов\w+ книжк', 'документы о стаже'), (r'поликлиник', 'клиника, врач'), (r'диспансер', 'профилактический осмотр'), (r'завуч', 'заместитель директора'),
           (r'нормоконтрол', 'проверка оформления'), (r'олимпиад', 'конкурс'), (r'дольщик', 'покупатель, новосёл'), (r'миллионник|райцентр|областн\w+', 'крупный город'),
           (_W + r'област(?:ь|и|ью|ей)' + _E, 'пригороды, регион'), (r'госпошлин', 'судебный сбор'), (r'судебн\w+ приказ', 'решение суда о долге'), (r'пристав', 'взыскание по суду'),
           (r'без движения', 'суд вернул на доработку'), (r'валютн\w+ контрол', 'проверка платежей за границу'), (r'маркиров', 'этикетка, код на упаковке, пометка «реклама»'),
           (r'ветсертификат|ветконтрол|ветсправк', 'документы на партию'), (r'автогражданк', 'обязательная автостраховка'), (r'онлайн-касс', 'касса'), (r'банк-клиент|клиент-банк', 'онлайн-банк'),
           (r'(?<![А-Яа-яЁё])(?:[Уу]збек|[Тт]аджик|[Кк]азах|[Бб]елару|[Бб]елорус|[Кк]иргиз|[Кк]ыргыз|[Аа]рмен|[Аа]зербайдж|[Мм]олдав|[Тт]уркмен)', 'без страны'), (r'[Рр]усск', 'язык и литература; по-человечески'),
           (r'[Гг]осуслуг', 'городской портал'), (r'соцзащит', 'социальная служба'), (r'[Сс]анатор', 'курорт с лечением'), (r'[Пп]ут[её]вк', 'отдых, бронь, тур'),
           (r'гарантирующ\w+ поставщик|[Ээ]нергосбыт', 'поставщик электроэнергии'), (r'[Фф]едеральн', 'национальный, крупный'), (r'перевод\w* (?:на карт|по номер)', 'быстрый перевод'),
           (r'акт\w* сверк', 'сверка, отчёт о сверке'), (r'акт\w{0,3} и сч[её]т|сч[её]т\w{0,2} и акт', 'счёт и отчёт'), (r'договор\w*-заявк', 'заявка на рейс, договор на рейс'), (r'диагностическ\w+ карт', 'техосмотр'),
           (r'декларац\w+ соответстви', 'сертификат'), (r'протокол\w* разногласи', 'правки к договору'), (r'банкротств\w+ граждан', 'банкротство частных лиц'), (r'обращени\w+ граждан', 'письма жителей')],
    'en': [(r'[Ss]ole proprietor|[Ii]ndividual entrepreneur|' + _W + r'LLCs?' + _E + r'|[Ll]egal entit|[Nn]atural person', 'freelancer, small business; company'), (r'[Ss]implified tax', 'tax'),
           (r'(?:[Mm]edical|[Hh]ealth) (?:record )?book', 'food handler card'), (r'[Bb]ailiff', 'court-ordered collection'), (r'[Ss]tate (?:duty|fee)', 'court fee'), (r'[Cc]urrency control', 'cross-border payment checks'),
           (r'[Oo]lympiad', 'contest, competition'), (r'[Pp]olyclinic', 'clinic'), (r'[Ss]anatori', 'health resort'), (r'[Oo]blast|[Rr]egional capital|[Mm]illion-plus', 'major city, metro area'),
           (r'[Ll]abell?ing (?:code|system)|[Mm]andatory labell?ing|[Mm]arking code', 'tracking code, product tracking'), (r'(?:[Vv]et|[Vv]eterinary) (?:certificate|control|system)', 'lot paperwork, traceability system'),
           (r'FB[OS]' + _E, 'marketplace-fulfilled; seller-fulfilled'), (r'Uzbek|Tajik|Kazakh|Belarus|Kyrgyz|Armenia|Azerbaij|Moldov|' + _W + r'CIS' + _E, 'no country'), (r'Russian', 'language arts'),
           (r'[Gg]overnment services portal|[Ss]tate (?:services|housing) portal|[Hh]ousing (?:services )?portal', 'city services portal'), (r'[Oo]nline cash register', 'POS, register'),
           (r'[Ee]quity holder|[Ss]hared construction', 'home buyer'), (r'[Tt]ax invoice', 'invoice'), (r'[Ee]-document|[Ee]lectronic document (?:exchange|management|flow)', 'EDI; e-signature'),
           (r'[Gg]uaranteeing supplier', 'electricity supplier'), (r'[Cc]losing documents', 'final paperwork'), (r'\b[Aa]cts? of (?:completed|acceptance|reconciliation)|[Aa]cceptance acts?' + _E, 'sign-off; statement')],
}
# сокращения, которые знает любой владелец; остальные — словами (или международным: CRM, ERP, EDI)
ABBR_OK = set('ИИ СМС ТЗ ТО НДС МРТ КТ УЗИ ЭКГ ПО ИТ ТВ ПК ЧПУ СМИ ЛОР ПВХ МФУ ООН ОАЭ США ЕС ОС СДВГ КПТ ЛФК ЭКО МСФО ЧП УЗО ТЭН ЛЭП ФИО ДНК ТРИЗ'.split())
ABBR = re.compile(r'(?<![А-Яа-яЁёA-Za-z0-9«])[А-ЯЁ]{2,6}(?![А-Яа-яЁё»])')
ABBR_HINT = {'ЭДО': 'электронные документы, электронная подпись', 'СЭД': 'система документооборота', 'МИС': 'программа клиники', 'ЭМК': 'карта пациента', 'КП': 'предложение, смета', 'УК': 'управляющая компания',
             'ОТК': 'контролёр качества', 'ПТО': 'инженер проекта, сметчик', 'ГИП': 'главный инженер проекта', 'ДТП': 'авария', 'РЦ': 'распределительный центр, склад', 'СКУД': 'система пропусков',
             'ТСД': 'сканер', 'ЛИМС': 'система лаборатории', 'ЛИС': 'система лаборатории', 'АБС': 'банковская система', 'ВЭД': 'импорт и экспорт', 'СБ': 'служба безопасности', 'ИБ': 'безопасность',
             'ОТ': 'охрана труда', 'СТО': 'автосервис', 'СТОА': 'автосервис', 'ГСМ': 'топливо', 'СЗР': 'средства защиты растений', 'ЖБИ': 'бетонные изделия', 'ХАССП': 'журнал безопасности продуктов',
             'ПВЗ': 'пункт выдачи', 'ФОТ': 'расходы на зарплаты', 'ДДС': 'движение денег', 'ВКР': 'дипломные работы', 'РПД': 'программы курсов', 'ФОС': 'задания для экзаменов', 'ТКП': 'предложение',
             'СТМ': 'собственная марка', 'ЦОД': 'дата-центр', 'ЖК': 'жилой комплекс', 'ТЦ': 'торговый центр', 'ПОД': 'противодействие отмыванию', 'ТН': 'таможенный код; накладная', 'МСБ': 'малый и средний бизнес',
             'ИП': 'предприниматель', 'ООО': 'компания', 'ЖКХ': 'коммунальные услуги', 'ППР': 'плановый ремонт', 'КПП': 'проходная, въезд', 'АЧС': 'чума свиней', 'МНН': 'действующее вещество'}
LIMITS = {'title': (72, 82), 'hook': (150, 185), 'question': (125, 145)}


def hits(t, lang):
    """Находки в одной строке: русские сервисы, ведомства, законы, города; латинские названия."""
    out = []
    if lang == 'ru':
        out += [m.group(0) for m in HARD_RU.finditer(t)]
        for m in LAT.finditer(t):
            w = m.group(0)
            if w not in LAT_OK and w.rstrip('-') not in LAT_OK and (not re.fullmatch(r'[a-z][a-z\-]*', w) or LAT_BAD_LOWER.match(w)):
                out.append(w)
    else:
        out += [m.group(0) for m in HARD_EN.finditer(t)]
        for m in LAT.finditer(t):
            if m.group(0) in EN_BRANDS or m.group(0).split('.')[0] in ('Kontur', 'Yandex', 'Bitrix24'):
                out.append(m.group(0))
        out += EN_BRAND2.findall(t)
    out += ['%s → %s' % (m.group(0), hint) for rx, hint in LOCAL[lang] for m in re.finditer(rx, t, re.I)]   # «Завуч» и «Поликлиника» в начале фразы — те же слова
    if lang == 'ru':
        out += ['%s → %s' % (w, ABBR_HINT.get(w, 'словами')) for w in ABBR.findall(t) if w not in ABBR_OK]
    return sorted(set(out))


def soft(t):
    return sorted(set(m.group(0) for m in SOFT.finditer(t)))


# --- данные ---------------------------------------------------------------------------------------------------------------

def sub_of(cid):
    return cid.split('-')[0]


def jread(kind, sub, default=None):
    p = os.path.join(LAYER, kind, sub + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def load():
    subs, funcs, data = B.load(SRC)
    return subs, funcs, data, B.load_en()


def fresh_index(subs, funcs, data, en):
    out = {}
    for lang in ('ru', 'en'):
        d = B.index(subs, funcs, data, en, lang)
        out[lang] = {c[0]: c for c in d['cases']}
        if lang == 'ru':
            out['subs'] = d['subs']
    return out


def slots(s, e, f, nu):
    """Все тексты кейса: (адрес, ru, en). Агенты — по одному: agents[i]."""
    for k in B.TEXT + ['hook']:
        if k == 'agents':
            for i in range(max(len(s['agents']), len(e['agents']))):
                yield 'agents[%d]' % i, (s['agents'][i:i + 1] or [''])[0], (e['agents'][i:i + 1] or [''])[0]
        else:
            yield k, s[k], e[k]
    if f:
        yield 'ftitle', f['title'][0], f['title'][1]
        yield 'kc', f['kc'][0], f['kc'][1]
        for i, st in enumerate(f['stages']):
            yield 'stage%d' % i, st[0], st[1]
        for kind, L in (('ops', 'O'), ('tobe', 'T')):
            for i, o in enumerate(f[kind]):
                for k in ('n', 'w', 't', 'alt', 'loop', 'at', 'bt'):
                    if isinstance(o.get(k), list):
                        yield '%s%d.%s' % (L, i, k), o[k][0], o[k][1]
        yield 'end', f['end'][0], f['end'][1]
    if nu:
        yield 'nu', nu['ru'], nu['en']


def todo():
    """Задания по кейсам: скучные нюансы (проверка интереса — 2 из 3) и длины — neutral-todo.json рядом (сделанное из него убирают)."""
    for p in (os.path.join(WORK, 'todo.json'), os.path.join(HERE, 'neutral-todo.json')):
        if os.path.exists(p):
            return json.load(open(p, encoding='utf-8'))
    return {}


# --- show / full ----------------------------------------------------------------------------------------------------------

def show(sub, full_cid=None):
    subs, funcs, data, en = load()
    ei = {x['id']: x for x in en[sub]['items']}
    F, N, T = jread('flow', sub, {}), jread('nuance', sub, {}), todo()
    print('%s — %s (%s)\n  en: %s (%s)' % (sub, subs[sub][0], subs[sub][1], en[sub]['sub']['name'], en[sub]['sub']['examples']))
    for s in data[sub]:
        cid = s['id']
        if full_cid and cid != full_cid:
            continue
        e, f, nu = ei[cid], F.get(cid), N.get(cid)
        print('=' * 100)
        print('%s  %s\n    %s' % (cid, s['title'], e['title']))
        print('  бизнес: %s · %s\n  вопрос: %s' % (s['company'], s['volume'], s['question']))
        rows = list(slots(s, e, f, nu))
        for addr, ru, en_ in rows:
            h = hits(ru, 'ru') + hits(en_, 'en')
            sf = soft(ru) + soft(en_)
            if full_cid or h or sf:
                mark = ('  ⚑ ' + ', '.join(h)) if h else ''
                mark += ('  · проверить: ' + ', '.join(sf)) if sf else ''
                print('  %-9s ru: %s%s\n  %-9s en: %s' % (addr, ru, mark, '', en_))
        if f and not full_cid:
            print('  агенты: %s' % ' | '.join(s['agents']))
            print('  шаги «Стало»: %s' % ' · '.join('T%d %s%s' % (j, st['n'][0], '' if st['x'] == 'ai' else ' (чел.)') for j, st in enumerate(f['tobe'])))
        if nu:
            print('  НЮАНС (шаг T%s «%s»):\n    ru: %s\n    en: %s' % (nu['tobe'], nu['n'], nu['ru'], nu['en']))
        for note in T.get(cid, []):
            print('  ▶ ЗАДАНИЕ: %s' % note)


# --- apply ----------------------------------------------------------------------------------------------------------------

SCEN = set(B.TEXT + ['hook']) - {'agents'}
STEP = re.compile(r'^([OT])(\d+)\.(n|w|t|alt|loop|at|bt)$')


def rename_agent(text, old, new):
    """Имя агента в тексте — с заглавной или посреди фразы со строчной; возвращает текст и сколько раз сменили."""
    def low(t):
        return t[0].lower() + t[1:] if t[1:2].islower() else t   # «HR agent» и «CRM-агент» остаются с заглавной
    return re.subn(r'(?<!\w)(?:%s|%s)(?!\w)' % (re.escape(old), re.escape(low(old))), lambda m: new if m.group(0) == old else low(new), text)


def apply(sub, path):
    with case_layers.locked():   # читаем слой, правим и пишем, пока никто другой его не держит (FR-SITE354)
        return _apply(sub, path)


def _apply(sub, path):
    edits = json.load(open(path, encoding='utf-8'))
    subs, funcs, data, en = load()
    sc = {s['id']: s for s in data[sub]}
    ent = jread('en', sub)
    ei = {x['id']: x for x in ent['items']}
    num, F, N = jread('num', sub, {}), jread('flow', sub, {}), jread('nuance', sub, {})
    log, err = [], []

    def rep(text, old, new, where):
        if old == '*':
            return new
        n = text.count(old)
        if n != 1:
            raise ValueError('%s: «%s» встречается %d раз в: %s' % (where, old, n, text))
        return text.replace(old, new)

    def pairs_of(cid):
        """Все строки [ru, en] схемы кейса — для переименования агента."""
        f = F.get(cid)
        if not f:
            return []
        out = [f['title'], f['kc'], f['end']] + f['stages']
        for o in f['ops'] + f['tobe']:
            out += [o[k] for k in ('n', 'w', 't', 'alt', 'loop', 'at', 'bt') if isinstance(o.get(k), list)]
        return out

    for i, ed in enumerate(edits):
        try:
            if not (isinstance(ed, list) and len(ed) == 5):
                raise ValueError('правка %d: нужно [кейс, адрес, язык, старое, новое]: %r' % (i, ed))
            cid, addr, lang, old, new = ed
            where = '%s %s %s' % (cid, addr, lang)
            if cid not in sc:
                raise ValueError('%s: нет кейса %s в подсегменте %s' % (where, cid, sub))
            if lang not in ('ru', 'en'):
                raise ValueError('%s: язык — ru или en' % where)
            li = 0 if lang == 'ru' else 1
            if addr != 'nu.tobe' and not (isinstance(new, str) and new.strip()):
                raise ValueError('%s: новое — непустой текст' % where)
            f = F.get(cid)
            if addr in SCEN:
                if lang == 'ru':
                    v = rep(sc[cid][addr], old, new, where)
                    oldv = sc[cid][addr]
                    sc[cid][addr] = v
                    num.setdefault(cid, {})[addr] = v
                else:
                    oldv = ei[cid][addr]
                    v = ei[cid][addr] = rep(oldv, old, new, where)
                if addr == 'title' and f:   # заголовок схемы — тот же заголовок с « / »
                    ft = f['title'][li]
                    if ft.replace(' / ', ' ') == oldv and ' / ' in ft:
                        head, tail = ft.split(' / ', 1)
                        if v.endswith(' ' + tail):
                            f['title'][li] = v[:-len(tail) - 1] + ' / ' + tail
                        elif v.startswith(head + ' '):
                            f['title'][li] = head + ' / ' + v[len(head) + 1:]
                        else:
                            log.append('%s: заголовок схемы (ftitle) поправьте сами — « / » перед концовкой' % where)
            elif addr == 'agents':
                lst = list(sc[cid]['agents'] if lang == 'ru' else ei[cid]['agents'])
                if lst.count(old) != 1:
                    raise ValueError('%s: агента «%s» нет в списке: %s' % (where, old, ' | '.join(lst)))
                lst[lst.index(old)] = new
                if lang == 'ru':
                    sc[cid]['agents'] = lst
                    num.setdefault(cid, {})['agents'] = lst
                else:
                    ei[cid]['agents'] = lst
                n = 0   # то же имя в схеме и в текстах сценария — и посреди фразы: «The risk agent rates…», «Когда агент сверки…»
                for pair in pairs_of(cid):
                    pair[li], k = rename_agent(pair[li], old, new)
                    n += k
                for k in SCEN:
                    tgt = sc[cid] if lang == 'ru' else ei[cid]
                    t, j = rename_agent(tgt[k], old, new)
                    if j:
                        n, tgt[k] = n + j, t
                        if lang == 'ru':
                            num.setdefault(cid, {})[k] = t
                log.append('%s: агент переименован, ещё замен в текстах: %d' % (where, n))
            elif addr in ('ftitle', 'kc', 'end') or re.match(r'^stage\d+$', addr):
                if not f:
                    raise ValueError('%s: у кейса нет схемы' % where)
                obj = {'ftitle': f['title'], 'kc': f['kc'], 'end': f['end']}.get(addr) or f['stages'][int(addr[5:])]
                obj[li] = rep(obj[li], old, new, where)
            elif STEP.match(addr):
                L, j, k = STEP.match(addr).groups()
                steps = f['ops' if L == 'O' else 'tobe'] if f else []
                if int(j) >= len(steps) or not isinstance(steps[int(j)].get(k), list):
                    raise ValueError('%s: нет такого поля схемы' % where)
                o = steps[int(j)]
                was = o[k][li]
                o[k][li] = rep(was, old, new, where)
                if L == 'T' and k == 'n' and lang == 'ru' and cid in N and N[cid]['tobe'] == int(j):
                    N[cid]['n'] = o[k][0]
            elif addr == 'nu':
                if cid not in N:
                    raise ValueError('%s: у кейса нет нюанса' % where)
                N[cid][lang] = rep(N[cid][lang], old, new, where)
            elif addr == 'nu.tobe':
                if cid not in N or not f or not isinstance(new, int) or not 0 <= new < len(f['tobe']):
                    raise ValueError('%s: новое — номер шага «Стало» (0…%d)' % (where, len(f['tobe']) - 1 if f else -1))
                N[cid]['tobe'] = new
                N[cid]['n'] = f['tobe'][new]['n'][0]
            else:
                raise ValueError('%s: неизвестный адрес %s' % (where, addr))
        except ValueError as ex:
            err.append(str(ex))
    if err:
        print('\n'.join('✗ ' + x for x in err))
        print('НИЧЕГО НЕ ЗАПИСАНО: исправьте правки и запустите снова')
        return False
    # нюанс стоит на шаге «Стало»: имя в нюансе — имя шага
    for cid, x in N.items():
        x['n'] = F[cid]['tobe'][x['tobe']]['n'][0]
    for kind, d in (('num', num), ('flow', F), ('nuance', N)):
        p = os.path.join(LAYER, kind, sub + '.json')
        if d or os.path.exists(p):
            case_layers.write(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    B.write_en(os.path.join(LAYER, 'en', sub + '.json'), ent)
    for x in log:
        print('·', x)
    print('записано правок: %d (%s)' % (len(edits), sub))
    return True


# --- lint -----------------------------------------------------------------------------------------------------------------

TITLE_X = re.compile(r'в\s+(\d+(?:[.,]\d+)?)\s+раз')
TITLE_X_EN = re.compile(r'(\d+(?:\.\d+)?)\s*(?:x\b|×|times)', re.I)
LESS_X = re.compile(r'\b\d+(?:\.\d+)?x (?:less|fewer)\b|\b(?:cut|down)\b.*\b\d+(?:\.\d+)?x\b(?! (?:faster|more|cheaper))')   # “5x less”, “cut … 5x”
LESS_P = re.compile(r'\bby (\d+)%|\b(\d+)% (?:less|fewer)\b')


def lint(subs_wanted):
    subs, funcs, data, en = load()
    idx = fresh_index(subs, funcs, data, en)
    NK.idx = lambda: idx   # нюансы проверяем по свежим текстам, а не по собранному индексу
    bad = []
    for sub in subs_wanted or sorted(data):
        ei = {x['id']: x for x in en[sub]['items']}
        F, N = jread('flow', sub, {}), jread('nuance', sub, {})
        for s in data[sub]:
            cid = s['id']
            e, f, nu = ei[cid], F.get(cid), N.get(cid)
            for addr, ru, en_ in slots(s, e, f, nu):
                for lang, t in (('ru', ru), ('en', en_)):
                    h = hits(t, lang)
                    if h:
                        bad.append('%s %s %s: %s — «%s»' % (cid, addr, lang, ', '.join(h), t[:90]))
                if CYR.search(en_):
                    bad.append('%s %s en: кириллица в английском' % (cid, addr))
            if f:
                bad += [p for p in BF.problems_of(cid, f, idx) if 'сценарий поменялся' not in p]
            for k, (mr, me) in LIMITS.items():
                if len(s[k]) > mr:
                    bad.append('%s %s ru: %d знаков, можно ≤ %d' % (cid, k, len(s[k]), mr))
                if len(e[k]) > me:
                    bad.append('%s %s en: %d знаков, можно ≤ %d' % (cid, k, len(e[k]), me))
            g = B.metric_gain(s['before'], s['after'], s['better'])
            for k in ('title', 'hook'):     # меньше в пять раз — это “80% less” (FR-SITE361)
                if LESS_X.search(e[k]):
                    bad.append('%s %s en: «%s» — по-английски это “80%% less”, “by 80%%”' % (cid, k, LESS_X.search(e[k]).group(0)[-40:]))
            m = LESS_P.search(e['title'])
            if m and g and g > 1 and s['better'] == '↓' and int(m.group(1) or m.group(2)) > 100 * (1 - 1 / g) + 1.6:
                bad.append('%s title en: «%s» больше, чем в метрике %s → %s' % (cid, m.group(0), s['before'], s['after']))
            for lang, t, rx in (('ru', s['title'], TITLE_X), ('en', e['title'], TITLE_X_EN)):
                m = rx.search(t)
                if m and g:
                    n = float(m.group(1).replace(',', '.'))
                    if n > g * 1.08 or n < g * 0.6:
                        bad.append('%s title %s: «%s» не сходится с метрикой %s → %s (×%.2f)' % (cid, lang, m.group(0), s['before'], s['after'], g))
        bad += NK.problems([sub])
    for b in bad:
        print('✗', b)
    print('OK' if not bad else '\n%d проблем' % len(bad))
    return not bad


def main(argv):
    if len(argv) >= 2 and argv[0] == 'show':
        show(argv[1])
    elif len(argv) == 2 and argv[0] == 'full':
        show(sub_of(argv[1]), argv[1])
    elif len(argv) == 3 and argv[0] == 'apply':
        sys.exit(0 if apply(argv[1], argv[2]) else 1)
    elif argv and argv[0] == 'lint':
        sys.exit(0 if lint(argv[1:]) else 1)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == '__main__':
    main(sys.argv[1:])
