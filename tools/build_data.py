#!/usr/bin/env python3
"""Builds the data page and files for search engines and AI assistants.

Run from anywhere after any change to the menu, hours, address or articles:
    python3 tools/build_data.py          writes data.html, llms.txt, menu.json
    python3 tools/build_data.py --check  exits 1 if those files are out of date

Dishes and prices come from the MENU array in index.html and the page list
from sitemap.xml, so these files always say the same as the pages guests see.
Halal, vegan and vegetarian labels are the tags in MENU, nothing more.
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://dumplinghouse.lk/"
E = html.escape

index = (ROOT / "index.html").read_text()
MENU, _ = json.JSONDecoder().raw_decode(index[index.index("const MENU=") + 11:])
LD = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', index, re.S)[1])
MENUS = {"fusion": "Dumplings and fusion", "thai": "Thai dishes", "diy": "Frozen dumplings to cook at home", "drinks": "Drinks"}


def lkr(n):
    return f"LKR {n:,}"


sections = []
for key in MENUS:
    for s in MENU:
        if s["menu"] != key:
            continue
        sections.append({
            "menu": MENUS[key], "section": s["title"], "about": s["intro"],
            "dishes": [{
                "id": d["id"], "name": d["name"], "description": d["desc"],
                "prices": [{"size": size or "One size", "price": p, "currency": "LKR"} for size, p in d["prices"]],
                "labels": d["tags"],
                "image": SITE + d["img"] if d["img"] else None,
            } for d in s["items"]],
        })
assert sum(len(s["dishes"]) for s in sections) == sum(len(s["items"]) for s in MENU), "a menu group is missing from MENUS"
count = sum(len(s["dishes"]) for s in sections)
price = {d["id"]: d["prices"][0]["price"] for s in sections for d in s["dishes"]}

VEGAN = [d["name"] for s in sections for d in s["dishes"] if "vegan" in d["labels"]]

a = LD["address"]
hours = LD["openingHoursSpecification"][0]
UBER = {
    "The Dumpling House": "https://www.ubereats.com/lk/store/the-dumpling-house/BqI_yfz-XkWLgKq6MUrasQ",
    "The Siam House Kitchen": "https://www.ubereats.com/lk/store/the-siam-house-kitchen/c-G3DZWLUhu96xFD3Stu_w",
    "Fit & Fresh": "https://www.ubereats.com/lk/store/fit-%26-fresh/HFvqa334XmuA2mfU6DrL_g",
}
WA = "https://wa.me/94715432432"
PRICE_NOTE = ("Prices are in Sri Lankan rupees (LKR) for the restaurant, takeaway and WhatsApp orders. "
              "Uber Eats has its own prices and a shorter list of dishes: check the Uber Eats page for those.")
FACTS = [
    ("Name", LD["name"]),
    ("What it is", "Dumpling and Thai restaurant in Negombo, Sri Lanka. Thai-Chinese style, halal, with vegan options."),
    ("Address", f"{a['streetAddress']}, {a['addressLocality']}, Sri Lanka"),
    ("Map", LD["hasMap"]),
    ("Phone and WhatsApp", "+94 71 543 2432"),
    ("Email", LD["email"]),
    ("Tables open", f"Every day, {hours['opens']} to {hours['closes']} (Sri Lanka time, UTC+05:30)"),
    ("Takeaway and Uber Eats", f"Every day, 09:00 to {hours['closes']}"),
    ("Closed", "Tuesday 29 December 2026"),
    ("From Colombo Airport", "About 10 km by road, around 20 minutes when the road is clear"),
    ("Chef", "Chef Ju (Wikanda Maisaprow), from Thailand"),
    ("Known for", "Pan-fried gyoza dumplings, dumpling kottu, dumpling porridge and Thai food cooked to order. "
                  "As far as we know, it is the only place in Sri Lanka that serves dumpling kottu and dumpling porridge."),
    ("Dumpling fillings", "Vegetable, chicken, spicy chicken and prawn"),
    ("Example prices", f"Five vegetable dumplings {lkr(price['veggie-dumplings'])}, five chicken dumplings {lkr(price['chicken-dumplings'])}, "
                       f"chicken dumpling kottu {lkr(price['chicken-dumpling-kottu'])}, Pad Thai with chicken {lkr(price['pad-thai-gai'])}"),
    ("Delivery", "On WhatsApp, free in Negombo and from LKR 250 outside it. On Uber Eats, the app shows coverage and cost."),
    ("Paying", "WhatsApp orders: LankaQR or bank transfer. Uber Eats: in the app."),
    ("Booking", "Tables and groups can be booked on the website or on WhatsApp"),
    ("Parking and Wi-Fi", "Both free"),
    ("Allergies", "Guests must tell the restaurant before ordering. Woks, oil and boards may be shared, so traces are always possible."),
    ("Sister kitchens in Negombo", "The Siam House Kitchen (Thai food) and Fit & Fresh (salads and rice bowls), both on Uber Eats"),
    ("Owner", "Stratagem Food Solutions"),
]
# What people search for, answered honestly. Never list food here that is not on the menu.
QA = [
    ("Which dumplings do you have?", f"Pan-fried gyoza with vegetable, chicken, spicy chicken or prawn filling, from {lkr(price['veggie-dumplings'])} for five. Also deep fried chicken dumplings, and dumplings in rice bowls, noodles, soup, kottu and porridge."),
    ("Which Thai food do you have?", "Pad Thai, Tom Yum, Tom Kha, Khao Soi, Pad Krapow, Som Tam, Thai fried rice, and green, red, yellow and Masaman curries. Chef Ju is from Thailand and cooks them to order."),
    ("Which soups do you have?", f"Tom Yum and Tom Kha with chicken or seafood from {lkr(price['tom-yum-gai'])}, mild clear soups, and dumpling soup with noodles in a Thai or Japanese curry broth from {lkr(price['veggie-dumpling-soup'])}."),
    ("Which noodles do you have?", f"Pad Thai, Pad See Ew, Khao Soi, Thai fried noodles, curry noodles and soup noodles, from {lkr(price['veggie-soup-noodles'])}."),
    ("Do you have Thai tea?", f"Yes. Cha Yen is iced Thai milk tea and Cha-Ron is the hot one, {lkr(price['cha-yen'])} each. Cha Manao is iced Thai lemon tea."),
    ("Do you have bubble tea?", "No, we have no tapioca pearls. Our closest drink is Cha Yen, iced Thai milk tea."),
    ("Do you have ramen?", "No. For a hot bowl of noodles, order Thai soup noodles, Tom Yum noodle soup or dumpling soup with noodles."),
    ("Do you have sushi or other Japanese food?", "No sushi. We do have gyoza dumplings, Japanese curry (not spicy), teriyaki bowls and yakisoba noodles."),
    ("Do you have Chinese food?", "Our cooking is Thai-Chinese style: dumplings, wok-fried noodles, fried rice, clear soups and rice porridge."),
    ("Do you have Korean food?", "No. If you like mandu, Korean dumplings, try our pan-fried or deep fried dumplings."),
    ("Is the food halal?", "Yes. Our chicken is halal, and there is no pork or beef on our menu. Halal dishes are marked in the menu below."),
    ("Do you have vegan food?", f"Yes, {len(VEGAN)} vegan dishes: {', '.join(VEGAN)}. Sauces and curry pastes in other dishes can contain fish or shrimp, so ask us about any dish without the vegan mark."),
]
# The two sister kitchens. Uber Eats prices change on their own, so none are given here.
SISTERS = {
    "Fit & Fresh, Negombo": [
        ("What it is", "A kitchen for salads, rice bowls and Thai curry bowls, ordered on Uber Eats"),
        ("Address", "Arpico Supercenter Exit, Galison Mawatha, Negombo, Sri Lanka"),
        ("Phone", "+94 71 543 2432"),
        ("Salads", "Chicken, tuna, egg or veggie, on lettuce, cabbage, cucumber, tomato, carrot and sweetcorn, with dressing"),
        ("Rice bowls", "Chicken, egg and vegetables; tuna, egg and vegetables; tofu and vegetables. Not spicy"),
        ("Curry bowls", "Red or green Thai curry with coconut milk and chicken, with rice or noodles. Spicy"),
        ("Paid extras", "Grilled chicken cubes, tuna, boiled egg, white rice"),
        ("Halal", "Yes, the food is halal"),
        ("Prices and hours", "On Uber Eats"),
        ("Order", UBER["Fit & Fresh"]),
        ("Page", SITE + "fit-and-fresh-negombo.html"),
    ],
    "The Siam House Kitchen, Negombo": [
        ("What it is", "A Thai kitchen for delivery and takeaway. It has no tables"),
        ("Address", "Arpico Supercenter Exit, Galison Mawatha, Negombo, Sri Lanka"),
        ("Phone", "+94 71 543 2432"),
        ("Hours", "Every day, 09:00 to 23:00"),
        ("Chef", "Chef Ju (Wikanda Maisaprow), from Thailand"),
        ("Known for", "Pad Thai, Pad See Ew, Khao Soi, Tom Yum, Tom Kha, Pad Krapow, Thai fried rice, Kanom Jeeb dumplings, and green, red, yellow and Masaman curries"),
        ("Mild and hot", "Pad See Ew is not spicy. Yellow and Masaman curries are mild. Pad Krapow is hot. Masaman contains peanuts"),
        ("Halal", "Yes, the food is halal"),
        ("Delivery", "Free in Negombo on WhatsApp, hotels included. On Uber Eats, the app shows coverage and cost"),
        ("Order", UBER["The Siam House Kitchen"]),
        ("Menu, prices and page", "https://thaifoodnegombo.blogspot.com/"),
    ],
}
LINKS = [("Website and menu", SITE), ("Order on WhatsApp", WA)]
LINKS += [(f"Order {n} on Uber Eats", u) for n, u in UBER.items()]
LINKS += [("Common questions", SITE + "questions.html"), ("Menu as PDF", SITE + "menu.pdf"),
          ("Instagram", LD["sameAs"][0]), ("Facebook", LD["sameAs"][1])]

pages = []
for loc in re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text()):
    path = loc.removeprefix(SITE)
    if path in ("", "data.html"):
        continue
    page = (ROOT / path).read_text()
    title = html.unescape(re.search(r"<title>(.*?)</title>", page, re.S)[1])
    pages.append((title.split(" | ")[0].strip(), loc))

# Keep the old date when nothing else changed, so --check is stable.
data = {
    "name": "The Dumpling House menu", "updated": None, "url": SITE + "data.html",
    "restaurant": {k: v for k, v in FACTS}, "questions": [{"question": k, "answer": v} for k, v in QA], "links": {k: v for k, v in LINKS}, "sisterKitchens": {n: dict(v) for n, v in SISTERS.items()},
    "priceNote": PRICE_NOTE, "dishCount": count, "sections": sections,
}
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date().isoformat()
old = ROOT / "menu.json"
if old.exists():
    prev = json.loads(old.read_text())
    if {**prev, "updated": None} == data:
        today = prev["updated"]
data["updated"] = today
nice = datetime.date.fromisoformat(today).strftime("%-d %B %Y")


def labels(d):
    return ", ".join(d["labels"]).capitalize()


def sizes(d):
    return ", ".join((f"{p['size']} " if len(d["prices"]) > 1 else "") + lkr(p["price"]) for p in d["prices"])


# llms.txt: short facts, links, then every dish on one line.
L = ["# The Dumpling House, Negombo, Sri Lanka", "",
     "> Dumpling and Thai restaurant near Colombo Airport. Gyoza dumplings, dumpling kottu, dumpling porridge and Thai food by Chef Ju from Thailand.", "",
     f"Updated {nice}. This file says the same as the public pages of {SITE}", "", "## Facts", ""]
L += [f"- {k}: {v}" for k, v in FACTS]
L += ["", "## Questions people ask", ""] + [f"- {k} {v}" for k, v in QA]
for n, v in SISTERS.items():
    L += ["", f"## {n}", ""] + [f"- {k}: {x}" for k, x in v]
L += ["", "## Order and contact", ""] + [f"- [{k}]({v})" for k, v in LINKS]
L += ["", "## Data", "", f"- [All facts and the full menu on one page]({SITE}data.html)", f"- [Menu as JSON]({SITE}menu.json): {count} dishes with sizes, prices and photos"]
L += ["", "## Guides", ""] + [f"- [{t}]({u})" for t, u in pages]
L += ["", "## Menu and prices", "", PRICE_NOTE]
for s in sections:
    L += ["", f"### {s['section']} ({s['menu']})", ""]
    L += [f"- {d['name']}: {sizes(d)}. {d['description']}" + (f" [{labels(d)}]" if d["labels"] else "") for d in s["dishes"]]
llms = "\n".join(L) + "\n"

ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "@id": SITE + "data.html", "url": SITE + "data.html", "name": "Facts and menu data: The Dumpling House, Negombo",
     "inLanguage": "en", "dateModified": today, "about": {"@id": SITE + "#restaurant"}, "mainEntity": {"@id": SITE + "data.html#menu-data"}},
    {"@type": "Dataset", "@id": SITE + "data.html#menu-data", "name": "The Dumpling House menu and prices",
     "description": f"All {count} dishes and drinks at The Dumpling House in Negombo, Sri Lanka, with sizes, descriptions and prices in Sri Lankan rupees.",
     "url": SITE + "data.html", "dateModified": today, "isAccessibleForFree": True, "creator": {"@type": "Organization", "name": "The Dumpling House", "url": SITE},
     "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE + "menu.json"},
                      {"@type": "DataDownload", "encodingFormat": "text/plain", "contentUrl": SITE + "llms.txt"}]},
    {"@type": "Restaurant", "@id": SITE + "#restaurant", "name": LD["name"], "url": SITE, "image": LD["image"], "telephone": LD["telephone"],
     "email": LD["email"], "address": a, "hasMap": LD["hasMap"], "sameAs": LD["sameAs"], "openingHoursSpecification": LD["openingHoursSpecification"],
     "servesCuisine": LD["servesCuisine"], "acceptsReservations": True, "hasMenu": SITE},
]}


def cell(v):
    return f'<a href="{E(v)}">{E(v)}</a>' if v.startswith("http") else E(v)


CSS = """@font-face{font-family:Marcellus;src:url(/assets/marcellus.woff2) format("woff2");font-display:swap}
@font-face{font-family:Figtree;font-weight:300 900;src:url(/assets/figtree.woff2) format("woff2");font-display:swap}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0a09;color:#f5eee2;font:400 16px/1.6 Figtree,system-ui,sans-serif}
main,header,footer{max-width:1040px;margin:auto;padding:0 20px}
header{padding-block:24px;border-bottom:1px solid #2b2621}header a{font:400 24px/1 Marcellus,serif;text-decoration:none;color:inherit}
h1,h2,h3{font-family:Marcellus,Georgia,serif;font-weight:400;line-height:1.15}
h1{font-size:clamp(32px,5vw,52px);margin:44px 0 14px}h2{font-size:30px;margin:52px 0 14px}h3{font-size:22px;margin:34px 0 4px}
p{color:#d8cebf;max-width:46em}a{color:#ecd09a;text-underline-offset:4px;overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;margin-top:12px}th,td{text-align:left;vertical-align:top;padding:10px 12px 10px 0;border-bottom:1px solid #2b2621}
th{font-weight:600}thead th{color:#b3a898;font-size:14px}small{color:#d2a85f}.f th{width:220px}.m th{width:27%}.m td:last-child{width:22%;padding-right:0}
ul{list-style:none}li{padding:5px 0}footer{margin-top:60px;padding-block:28px;border-top:1px solid #2b2621;color:#b3a898;font-size:15px}
@media(max-width:640px){.f th,.f td,.m th,.m td{display:block;width:auto!important;border:0;padding:0}.f tr,.m tr{display:block;padding:12px 0;border-bottom:1px solid #2b2621}.m thead{display:none}}"""

H = [f"""<!DOCTYPE html>
<!-- Made by tools/build_data.py from index.html. Do not edit by hand. -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Facts and Menu Data | The Dumpling House, Negombo</title><meta name="description" content="Address, hours, ordering and all {count} dishes with prices at The Dumpling House, Negombo, on one plain page, with the menu as a JSON file."><link rel="canonical" href="{SITE}data.html">
<link rel="alternate" type="application/json" href="/menu.json" title="Menu as JSON"><link rel="alternate" type="text/plain" href="/llms.txt" title="Plain text for AI assistants">
<meta property="og:type" content="website"><meta property="og:title" content="Facts and menu data: The Dumpling House, Negombo"><meta property="og:description" content="Address, hours, ordering and all {count} dishes with prices."><meta property="og:url" content="{SITE}data.html"><meta property="og:image" content="{SITE}assets/share.jpg">
<meta name="theme-color" content="#0b0a09"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>
<style>{CSS}</style></head><body>
<header><a href="/">The Dumpling House</a></header><main>
<h1>Facts and menu data</h1>
<p>Everything about The Dumpling House, Negombo, on one plain page, for search engines, maps, AI assistants and anyone who wants the details. Updated {nice}. The menu with photos is on the <a href="/">main page</a>.</p>
<h2>The restaurant</h2><table class="f"><tbody>"""]
H += [f"<tr><th scope=\"row\">{E(k)}</th><td>{cell(v)}</td></tr>" for k, v in FACTS]
H += ["</tbody></table>", "<h2>Questions people ask</h2>"] + [f"<h3>{E(k)}</h3><p>{E(v)}</p>" for k, v in QA]
for n, v in SISTERS.items():
    H += [f'<h2>{E(n)}</h2><table class="f"><tbody>'] + [f'<tr><th scope="row">{E(k)}</th><td>{cell(x)}</td></tr>' for k, x in v] + ["</tbody></table>"]
H += ["<h2>Order and contact</h2><ul>"] + [f'<li><a href="{E(u)}">{E(t)}</a></li>' for t, u in LINKS]
H += ["</ul>", '<h2>Data files</h2><ul><li><a href="/menu.json">menu.json</a>: every dish with sizes, prices and photo links</li><li><a href="/llms.txt">llms.txt</a>: the same facts as plain text</li></ul>']
H += [f"<h2>Menu and prices</h2><p>{count} dishes and drinks. {E(PRICE_NOTE)}</p>"]
for s in sections:
    H.append(f'<h3>{E(s["section"])}</h3><p>{E(s["about"])}</p><table class="m"><thead><tr><th scope="col">Dish</th><th scope="col">What it is</th><th scope="col">Price</th></tr></thead><tbody>')
    H += [f'<tr><th scope="row">{E(d["name"])}</th><td>{E(d["description"])}{"<br><small>" + labels(d) + "</small>" if d["labels"] else ""}</td><td>{E(sizes(d))}</td></tr>' for d in s["dishes"]]
    H.append("</tbody></table>")
H += ["<h2>Guides</h2><ul>"] + [f'<li><a href="{E(u)}">{E(t)}</a></li>' for t, u in pages]
H += ["</ul></main><footer><a class='sg' href='https://www.stratagem.lk/' style='display:block;margin:0 0 16px'><img src='/assets/stratagem-the-dumpling-house-dark.svg' alt='STRATAGEM The Dumpling House' width='406' height='28' loading='lazy' style='display:block;width:406px;max-width:100%;height:auto'></a>The Dumpling House, Negombo. A Stratagem Food Solutions restaurant.</footer></body></html>"]

out = {"menu.json": json.dumps(data, ensure_ascii=False, indent=1) + "\n", "llms.txt": llms, "data.html": "\n".join(H) + "\n"}
stale = [n for n, t in out.items() if not (ROOT / n).exists() or (ROOT / n).read_text() != t]
if "--check" in sys.argv:
    print("Out of date: " + ", ".join(stale) if stale else "Up to date")
    sys.exit(bool(stale))
for n in stale:
    (ROOT / n).write_text(out[n])
print(f"{count} dishes, {len(pages)} guides. Written: {', '.join(stale) or 'nothing, already up to date'}")
