from __future__ import annotations

"""Complete pure-Python catalog of 56 worldwide adventure sports & activities,
FX currency conversion, and country trip-time recommendations for TripPilot AI.
"""

FX_RATES_FROM_EUR: dict[str, dict] = {
    "EUR": {"symbol": "€", "rate": 1.0, "name": "Euro (EUR)"},
    "USD": {"symbol": "$", "rate": 1.09, "name": "US Dollar (USD)"},
    "INR": {"symbol": "₹", "rate": 91.0, "name": "Indian Rupee (INR)"},
    "GBP": {"symbol": "£", "rate": 0.85, "name": "British Pound (GBP)"},
    "JPY": {"symbol": "¥", "rate": 164.0, "name": "Japanese Yen (JPY)"},
    "AUD": {"symbol": "A$", "rate": 1.66, "name": "Australian Dollar (AUD)"},
    "CAD": {"symbol": "C$", "rate": 1.49, "name": "Canadian Dollar (CAD)"},
    "AED": {"symbol": "AED ", "rate": 4.0, "name": "UAE Dirham (AED)"},
    "CHF": {"symbol": "CHF ", "rate": 0.94, "name": "Swiss Franc (CHF)"},
    "THB": {"symbol": "฿", "rate": 38.0, "name": "Thai Baht (THB)"},
}

COUNTRY_TIME_RECS: dict[str, dict] = {
    "india": {"val": 2, "unit": "months", "label": "2–3 months", "reason": "28 states + Delhi (~12,900 km) — 2–3 days per hub plus travel time."},
    "japan": {"val": 14, "unit": "days", "label": "14–21 days", "reason": "8 major regions from Tokyo to Kyoto, Osaka, Hokkaido & Okinawa."},
    "united states": {"val": 1, "unit": "months", "label": "1–2 months", "reason": "Coast-to-coast across 11 major cities & national parks."},
    "usa": {"val": 1, "unit": "months", "label": "1–2 months", "reason": "Coast-to-coast across 11 major cities & national parks."},
    "france": {"val": 12, "unit": "days", "label": "10–14 days", "reason": "8 regions from Paris and Normandy to the Alps and Riviera."},
    "italy": {"val": 12, "unit": "days", "label": "10–14 days", "reason": "6 classic stops from Milan & Venice to Rome, Naples & Sicily."},
    "united kingdom": {"val": 10, "unit": "days", "label": "10–14 days", "reason": "7 stops spanning London, Oxford, Bath, Lake District & Scotland."},
    "uk": {"val": 10, "unit": "days", "label": "10–14 days", "reason": "7 stops spanning London, Oxford, Bath, Lake District & Scotland."},
    "thailand": {"val": 12, "unit": "days", "label": "10–14 days", "reason": "5 key stops from Bangkok & Chiang Mai to Phuket, Krabi & Samui."},
    "australia": {"val": 21, "unit": "days", "label": "3–4 weeks", "reason": "6 vast stops including Sydney, Melbourne, Barrier Reef, Uluru & Perth."},
    "germany": {"val": 10, "unit": "days", "label": "10–12 days", "reason": "5 major cities from Berlin & Hamburg to Munich & the Rhine."},
    "spain": {"val": 10, "unit": "days", "label": "10–14 days", "reason": "5 highlights across Barcelona, Madrid, Valencia, Seville & Granada."},
}


def get_country_time_rec(country: str) -> dict:
    k = (country or "").strip().lower()
    return COUNTRY_TIME_RECS.get(
        k,
        {
            "val": 10,
            "unit": "days",
            "label": "7–14 days",
            "reason": "Good starting duration for a flexible trip — adjust days, months, or years anytime.",
        },
    )


def get_recommended_stay(city: str) -> dict:
    c = (city or "").lower()
    big = [
        "tokyo", "new york", "paris", "london", "new delhi", "mumbai", "bangkok", "rome",
        "los angeles", "sydney", "kolkata", "bengaluru", "chennai", "hyderabad", "berlin",
        "madrid", "barcelona", "osaka",
    ]
    med = [
        "kyoto", "milan", "florence", "venice", "san francisco", "chicago", "miami", "seattle",
        "jaipur", "kochi", "goa", "panaji", "edinburgh", "melbourne", "munich", "chiang mai",
        "hiroshima", "sapporo", "naples", "seville", "granada", "lyon", "nice", "bordeaux",
        "gangtok", "shimla", "shillong", "amritsar", "ahmedabad", "bhopal", "guwahati",
    ]
    if any(h in c for h in big):
        return {"days": "3–4 days", "per_day": "6–7 hrs/day", "per_place": "2–3 hrs per main sight"}
    if any(h in c for h in med):
        return {"days": "2–3 days", "per_day": "5–6 hrs/day", "per_place": "1.5–2.5 hrs per main sight"}
    return {"days": "1–2 days", "per_day": "4–5 hrs/day", "per_place": "1–2 hrs per main sight"}


def fmt_money(eur_amount: float, currency: str) -> str:
    fx = FX_RATES_FROM_EUR.get(currency, FX_RATES_FROM_EUR["EUR"])
    return f"{fx['symbol']}{round(eur_amount * fx['rate']):,}"


ADVENTURE_CATALOG: list[dict] = [
    # AIR
    {"id": "skydiving", "category": "Air", "name": "Skydiving", "icon": "🪂", "level": "Thrill → Pro", "trial_eur": 220, "learn_eur": 1850, "master_eur": 9500, "cert": "USPA · BPA · APF", "cert_steps": "Tandem jump → AFF (7–8 jumps) → A-License (25 jumps) → Instructor (500+ jumps).", "destinations": "Interlaken (Switzerland), Queenstown (NZ), Dubai (UAE), Empuriabrava (Spain), Mysore (India)", "career": "Tandem Master, AFF Instructor, Camera Flyer (€3,000–€6,500+/mo)"},
    {"id": "paragliding", "category": "Air", "name": "Paragliding", "icon": "🪁", "level": "Moderate → Pro", "trial_eur": 95, "learn_eur": 950, "master_eur": 5200, "cert": "APPI · BHPA · USHPA · IPPI", "cert_steps": "Discovery flight → P1/P2 Club Pilot (~2 wks) → P3/P4 cross-country → Tandem Commercial License.", "destinations": "Bir Billing (India), Ölüdeniz (Turkey), Pokhara (Nepal), Annecy/Chamonix (France)", "career": "Tandem Pilot, Instructor, Cross-Country Guide (€2,000–€5,500/mo)"},
    {"id": "hang-gliding", "category": "Air", "name": "Hang Gliding", "icon": "🪽", "level": "Thrill → Pro", "trial_eur": 140, "learn_eur": 1100, "master_eur": 5800, "cert": "USHPA · BHPA · HGFA", "cert_steps": "Discovery tandem → H1/H2 Pilot → thermalling → Tandem Instructor.", "destinations": "Rio de Janeiro (Brazil), Queenstown (NZ), Interlaken (Switzerland)", "career": "Tandem Hang Gliding Pilot, Instructor (€2,000–€5,000/mo)"},
    {"id": "wingsuit", "category": "Air", "name": "Wingsuit Flying", "icon": "🦇", "level": "Extreme", "trial_eur": 260, "learn_eur": 2200, "master_eur": 12000, "cert": "USPA / BPA (200+ skydives required)", "cert_steps": "Skydiving A–C Licenses (200 jumps) → First Flight Course (FFC) → formation & terrain.", "destinations": "Chamonix (France), Lauterbrunnen (Switzerland), Moab (USA)", "career": "Wingsuit Coach, Aerial Stunt Performer (€3,500–€8,000+/mo)"},
    {"id": "hot-air-balloon", "category": "Air", "name": "Hot Air Ballooning", "icon": "🎈", "level": "Easy → Pro", "trial_eur": 180, "learn_eur": 3500, "master_eur": 14000, "cert": "FAA / EASA / CAA Commercial Balloon Pilot", "cert_steps": "Private Pilot (10–16 flight hrs) → Commercial Pilot (35+ hrs + exam).", "destinations": "Cappadocia (Turkey), Luxor (Egypt), Serengeti (Tanzania), Albuquerque (USA)", "career": "Commercial Balloon Pilot, Operator (€2,500–€6,000/mo)"},
    {"id": "paramotoring", "category": "Air", "name": "Paramotoring (PPG)", "icon": "🪂", "level": "Moderate → Pro", "trial_eur": 160, "learn_eur": 1800, "master_eur": 6000, "cert": "USPPA · BHPA · APPI PPG", "cert_steps": "PPG1 ground handling → PPG2 solo flights → PPG3 XC → Instructor.", "destinations": "Ölüdeniz (Turkey), Algarve (Portugal), Goa (India), Florida (USA)", "career": "PPG Instructor, Aerial Photo Pilot (€2,000–€4,500/mo)"},
    {"id": "helicopter-tour", "category": "Air", "name": "Helicopter Flying & Tours", "icon": "🚁", "level": "Beginner → Pro", "trial_eur": 220, "learn_eur": 9000, "master_eur": 55000, "cert": "FAA / EASA / DGCA PPL(H) & CPL(H)", "cert_steps": "Discovery flight → PPL(H) (45+ hrs) → Commercial CPL(H) (150+ hrs).", "destinations": "Hawaii (USA), Queenstown (NZ), Grand Canyon (USA), Everest (Nepal)", "career": "Tour Pilot, Mountain Rescue, Charter Pilot (€4,000–€12,000+/mo)"},
    {"id": "microlight", "category": "Air", "name": "Microlight & Ultralight Flying", "icon": "🛩️", "level": "Moderate → Pro", "trial_eur": 110, "learn_eur": 3200, "master_eur": 12000, "cert": "NPPL(M) · EASA UL", "cert_steps": "25+ training hrs, theory exams, solo nav & flight test.", "destinations": "Pokhara (Nepal), Mysore (India), Cotswolds (UK)", "career": "Scenic Pilot, Flight Instructor (€2,200–€5,000/mo)"},
    {"id": "zipline", "category": "Air", "name": "Ziplining & Canopy Tours", "icon": "🌲", "level": "Easy", "trial_eur": 35, "learn_eur": 280, "master_eur": 1500, "cert": "ACCT / ERCA Guide", "cert_steps": "Rope-course rescue, harness inspection & First Aid.", "destinations": "Monteverde (Costa Rica), Chiang Mai (Thailand), Rishikesh (India)", "career": "Canopy Guide, Safety Inspector (€1,400–€3,200/mo)"},
    {"id": "base-jumping", "category": "Air", "name": "BASE Jumping", "icon": "🪨", "level": "Extreme", "trial_eur": 350, "learn_eur": 2800, "master_eur": 15000, "cert": "200–500 skydives + First Jump Course", "cert_steps": "Master canopy accuracy → FJC at legal bridge.", "destinations": "Twin Falls (USA), Lauterbrunnen (Switzerland), Kjerag (Norway)", "career": "Stunt Coordinator, Rigging Specialist (sponsorship/film)"},
    # WATER
    {"id": "surfing", "category": "Water", "name": "Surfing", "icon": "🏄", "level": "Easy → Pro", "trial_eur": 40, "learn_eur": 350, "master_eur": 2200, "cert": "ISA · ASI", "cert_steps": "Surf rescue cert + ISA Level 1 Coach (2 days) + 20 practical hrs.", "destinations": "Sri Lanka, Bali (Indonesia), Varkala/Mulki (India), Nazaré (Portugal), Hawaii", "career": "Surf Coach, Camp Founder, Lifeguard (€1,500–€4,000/mo)"},
    {"id": "jetski", "category": "Water", "name": "Jet Skiing / PWC", "icon": "🚤", "level": "Easy → Moderate", "trial_eur": 70, "learn_eur": 280, "master_eur": 1400, "cert": "RYA PWC · NASBLA", "cert_steps": "1-day RYA PWC safety course → VHF radio license → Instructor.", "destinations": "Goa (India), Phuket (Thailand), Dubai (UAE), Miami (USA)", "career": "Watersports Instructor, Rescue Driver (€1,800–€3,800/mo)"},
    {"id": "diving", "category": "Water", "name": "Scuba Diving", "icon": "🤿", "level": "Beginner → Pro", "trial_eur": 65, "learn_eur": 380, "master_eur": 3800, "cert": "PADI · SSI · NAUI", "cert_steps": "Open Water (3–4 days) → Advanced → Rescue → Divemaster → OWSI Instructor.", "destinations": "Koh Tao (Thailand), Andamans (India), Dahab (Egypt), Great Barrier Reef", "career": "Divemaster, Scuba Instructor, Underwater Photographer (€1,200–€4,000+/mo)"},
    {"id": "freediving", "category": "Water", "name": "Freediving (Breath-Hold)", "icon": "🫧", "level": "Beginner → Pro", "trial_eur": 70, "learn_eur": 360, "master_eur": 3200, "cert": "AIDA · PADI · Molchanovs", "cert_steps": "Level 1 (10–20m) → Level 2/3 (30–40m) → Instructor.", "destinations": "Dahab (Egypt), Koh Tao (Thailand), Bali (Indonesia), Panglao (Philippines)", "career": "Freediving Instructor, Safety Diver (€1,500–€4,500/mo)"},
    {"id": "snorkeling", "category": "Water", "name": "Reef Snorkeling", "icon": "🐠", "level": "Easy", "trial_eur": 25, "learn_eur": 120, "master_eur": 900, "cert": "PADI Skin Diver · SSI Guide", "cert_steps": "Breath control, reef safety & water rescue basics.", "destinations": "Great Barrier Reef (Australia), Maldives, Silfra (Iceland), Andamans", "career": "Snorkel Guide, Marine Conservationist (€1,200–€2,800/mo)"},
    {"id": "cave-diving", "category": "Water", "name": "Cave & Cavern Diving", "icon": "🕳️", "level": "Extreme", "trial_eur": 150, "learn_eur": 1400, "master_eur": 6500, "cert": "TDI · GUE · IANTD", "cert_steps": "Advanced OW + Nitrox → Cavern → Intro Cave → Full Cave.", "destinations": "Tulum Cenotes (Mexico), Florida Springs (USA), Sardinia (Italy)", "career": "Technical Cave Instructor (€2,500–€6,000/mo)"},
    {"id": "open-water-swimming", "category": "Water", "name": "Open-Water Swimming", "icon": "🏊", "level": "Easy → Pro", "trial_eur": 20, "learn_eur": 250, "master_eur": 1800, "cert": "WOWSA · Swim England Coach", "cert_steps": "Endurance & sighting → cold-water safety → Coach cert.", "destinations": "Lake Geneva (Switzerland), Greek Islands, English Channel, Hawaii", "career": "Open-Water Coach, Safety Escort (€1,500–€3,500/mo)"},
    {"id": "sailing", "category": "Water", "name": "Sailing & Yachting", "icon": "⛵", "level": "Beginner → Pro", "trial_eur": 80, "learn_eur": 850, "master_eur": 7500, "cert": "RYA Day Skipper · Yachtmaster · ASA", "cert_steps": "Competent Crew → Day Skipper → Yachtmaster Offshore (2,500 NM).", "destinations": "Croatia, Greece, BVI, Goa (India), Algarve (Portugal)", "career": "Charter Skipper, Superyacht Captain (€2,500–€10,000+/mo)"},
    {"id": "kitesurfing", "category": "Water", "name": "Kitesurfing", "icon": "🌬️", "level": "Moderate → Pro", "trial_eur": 85, "learn_eur": 480, "master_eur": 2900, "cert": "IKO · BKSA", "cert_steps": "IKO Level 1–3 (9–12 hrs) → Assistant → Level 1 Instructor.", "destinations": "Tarifa (Spain), Rameswaram (India), Mui Ne (Vietnam), Cape Town", "career": "Kite Instructor, Club Manager (€1,800–€4,500/mo)"},
    {"id": "windsurfing", "category": "Water", "name": "Windsurfing", "icon": "🏄‍♂️", "level": "Moderate → Pro", "trial_eur": 55, "learn_eur": 380, "master_eur": 2200, "cert": "RYA · VDWS", "cert_steps": "Start → Intermediate → Powerboat safety → Instructor.", "destinations": "Tarifa (Spain), Lake Garda (Italy), Maui (USA)", "career": "Windsurfing Instructor (€1,500–€3,200/mo)"},
    {"id": "wakeboarding", "category": "Water", "name": "Wakeboarding & Waterskiing", "icon": "🌊", "level": "Easy → Moderate", "trial_eur": 45, "learn_eur": 300, "master_eur": 1900, "cert": "BWSW · IWWF", "cert_steps": "Cable/boat starts → tricks → boat driver & coach cert.", "destinations": "Dubai (UAE), Orlando (USA), Phuket (Thailand), Annecy (France)", "career": "Wake Park Coach (€1,500–€3,500/mo)"},
    {"id": "paddleboarding", "category": "Water", "name": "Stand-Up Paddleboarding (SUP)", "icon": "🛶", "level": "Easy", "trial_eur": 25, "learn_eur": 180, "master_eur": 1200, "cert": "ISA SUP · ASI", "cert_steps": "1-day safety course → SUP Level 1 Instructor.", "destinations": "Kerala (India), Lisbon (Portugal), Lake Bled (Slovenia)", "career": "SUP Tour Guide, SUP Yoga (€1,200–€2,800/mo)"},
    {"id": "rafting", "category": "Water", "name": "White-Water Rafting", "icon": "🚣", "level": "Easy → Thrill", "trial_eur": 35, "learn_eur": 420, "master_eur": 2600, "cert": "IRF · ACA", "cert_steps": "Swiftwater rescue + CPR → Class III Guide → Class IV/V Leader.", "destinations": "Rishikesh (India), Trishuli (Nepal), Zambezi (Zambia), Colorado River", "career": "River Guide, Rescue Specialist (€1,500–€3,800/mo)"},
    {"id": "sea-kayaking", "category": "Water", "name": "Sea Kayaking", "icon": "🚣", "level": "Easy → Moderate", "trial_eur": 45, "learn_eur": 320, "master_eur": 2100, "cert": "ACA · British Canoeing", "cert_steps": "Strokes & wet exits → tides & nav → Sea Kayak Leader.", "destinations": "Norwegian Fjords, Ha Long Bay (Vietnam), Krabi (Thailand)", "career": "Coastal Kayak Guide (€1,600–€3,800/mo)"},
    {"id": "canyoning", "category": "Water", "name": "Canyoning / Canyoneering", "icon": "💦", "level": "Moderate → Thrill", "trial_eur": 75, "learn_eur": 600, "master_eur": 3800, "cert": "ICOpro · UIAA", "cert_steps": "Guided canyon → rope & swiftwater rescue → Guide cert.", "destinations": "Interlaken (Switzerland), Madeira (Portugal), Zion (USA)", "career": "Canyoning Guide (€2,000–€4,200/mo)"},
    {"id": "flyboarding", "category": "Water", "name": "Flyboarding (Hydroflight)", "icon": "🚀", "level": "Moderate", "trial_eur": 95, "learn_eur": 450, "master_eur": 2000, "cert": "Operator safety + PWC license", "cert_steps": "30-min flight → spins → certified instructor.", "destinations": "Dubai (UAE), Goa (India), Cancún (Mexico)", "career": "Flyboard Instructor (€1,800–€4,000/mo)"},
    {"id": "shark-diving", "category": "Water", "name": "Shark & Whale Diving", "icon": "🦈", "level": "Moderate", "trial_eur": 140, "learn_eur": 520, "master_eur": 3500, "cert": "PADI/SSI Open Water (non-cage)", "cert_steps": "Cage dives need no cert; open dives need scuba license.", "destinations": "Gansbaai (South Africa), Oahu (Hawaii), Maldives", "career": "Marine Guide, Cameraman (€2,000–€5,000/mo)"},
    {"id": "cliff-diving", "category": "Water", "name": "Cliff Diving & Coasteering", "icon": "🌊", "level": "Moderate → Thrill", "trial_eur": 45, "learn_eur": 280, "master_eur": 1800, "cert": "NCC Coasteering Guide", "cert_steps": "Guided jumps → tide reading → lifeguard/guide cert.", "destinations": "Pembrokeshire (UK), Algarve (Portugal), Mostar (Bosnia)", "career": "Coasteering Guide (€1,500–€3,200/mo)"},
    {"id": "wing-foiling", "category": "Water", "name": "Wing Foiling", "icon": "🪁", "level": "Moderate → Pro", "trial_eur": 90, "learn_eur": 520, "master_eur": 2600, "cert": "IKO · RYA Wingsurfing", "cert_steps": "Wing control → foil lift → instructor course.", "destinations": "Cabarete, Tarifa (Spain), Lake Garda (Italy)", "career": "Wing Foil Coach (€1,800–€4,000/mo)"},
    # SNOW & ICE
    {"id": "skiing", "category": "Snow & Ice", "name": "Skiing", "icon": "⛷️", "level": "Beginner → Pro", "trial_eur": 95, "learn_eur": 650, "master_eur": 4500, "cert": "PSIA · BASI · CSIA · ISIA", "cert_steps": "Level 1 instructor (5–10 days) → Level 2/3 international.", "destinations": "Bansko (Bulgaria), Gulmarg (India), Chamonix (France), Niseko (Japan)", "career": "Ski Instructor, Patrol, Coach (€2,000–€5,000+/mo)"},
    {"id": "snowboarding", "category": "Snow & Ice", "name": "Snowboarding", "icon": "🏂", "level": "Beginner → Pro", "trial_eur": 90, "learn_eur": 580, "master_eur": 4200, "cert": "BASI · CASI · AASI", "cert_steps": "Turns → carving/park → Level 1–3 Instructor.", "destinations": "Niseko (Japan), Whistler (Canada), Val Thorens (France)", "career": "Snowboard Instructor (€2,000–€4,800/mo)"},
    {"id": "heliskiing", "category": "Snow & Ice", "name": "Heli-Skiing & Backcountry", "icon": "🚁", "level": "Extreme", "trial_eur": 650, "learn_eur": 2500, "master_eur": 11000, "cert": "IFMGA / ACMG + AIARE Avalanche", "cert_steps": "Off-piste mastery → AIARE 1/2 → Pro Ski Guide.", "destinations": "Revelstoke (Canada), Gulmarg (India), Alaska (USA)", "career": "Backcountry Guide (€4,000–€8,500/mo)"},
    {"id": "ice-climbing", "category": "Snow & Ice", "name": "Ice Climbing", "icon": "🧊", "level": "Moderate → Extreme", "trial_eur": 110, "learn_eur": 750, "master_eur": 5500, "cert": "AMGA · UIAA · BMC", "cert_steps": "Crampons & axes → lead ice screws → Alpine Guide.", "destinations": "Ouray (USA), Banff (Canada), Cogne (Italy), Rjukan (Norway)", "career": "Winter Mountain Guide (€2,500–€5,500/mo)"},
    {"id": "glacier-hiking", "category": "Snow & Ice", "name": "Glacier Trekking & Ice Caving", "icon": "🏔️", "level": "Easy → Moderate", "trial_eur": 85, "learn_eur": 480, "master_eur": 3600, "cert": "AIMG · NZMGA", "cert_steps": "Guided walk → crevasse rescue → Glacier Guide.", "destinations": "Skaftafell (Iceland), Franz Josef (NZ), Chamonix (France)", "career": "Glacier Guide (€2,200–€4,800/mo)"},
    {"id": "dog-sledding", "category": "Snow & Ice", "name": "Dog Sledding (Mushing)", "icon": "🐺", "level": "Easy → Moderate", "trial_eur": 130, "learn_eur": 600, "master_eur": 3000, "cert": "Arctic Safety & Animal Welfare", "cert_steps": "Half-day ride → apprentice season → licensed musher.", "destinations": "Tromsø (Norway), Lapland (Finland), Alaska (USA)", "career": "Mushing Guide (€1,800–€3,800/mo)"},
    {"id": "snowmobiling", "category": "Snow & Ice", "name": "Snowmobiling", "icon": "🛷", "level": "Easy → Moderate", "trial_eur": 110, "learn_eur": 450, "master_eur": 2200, "cert": "Driver license + Avalanche safety", "cert_steps": "Guided safari → terrain safety → guide.", "destinations": "Lapland (Finland), Svalbard (Norway), Yellowstone (USA)", "career": "Winter Safari Guide (€1,800–€3,600/mo)"},
    {"id": "polar-plunge", "category": "Snow & Ice", "name": "Ice Swimming & Polar Plunge", "icon": "🥶", "level": "Moderate", "trial_eur": 20, "learn_eur": 180, "master_eur": 1200, "cert": "IISA Safety & Breathwork", "cert_steps": "Cold showers → supervised dips → Coach cert.", "destinations": "Helsinki (Finland), Tromsø (Norway), Lake Baikal", "career": "Cold-Exposure Coach (€1,600–€3,800/mo)"},
    # LAND & MOUNTAIN
    {"id": "climbing", "category": "Land & Mountain", "name": "Rock Climbing", "icon": "🧗", "level": "Beginner → Pro", "trial_eur": 35, "learn_eur": 450, "master_eur": 6500, "cert": "AMGA · UIAA · BMC", "cert_steps": "Top-rope → Lead & anchors → SPI → IFMGA Guide.", "destinations": "Hampi (India), Krabi (Thailand), Yosemite (USA), Dolomites (Italy)", "career": "Climbing Coach, Mountain Guide (€2,500–€6,000+/mo)"},
    {"id": "mountaineering", "category": "Land & Mountain", "name": "High-Altitude Mountaineering", "icon": "⛰️", "level": "Moderate → Extreme", "trial_eur": 250, "learn_eur": 1400, "master_eur": 12000, "cert": "IFMGA · UIAA · NIM/HMI (India)", "cert_steps": "BMC (28 days) → AMC → 6,000m–8,000m climbs.", "destinations": "Ladakh (India), Everest/Annapurna (Nepal), Mont Blanc, Kilimanjaro", "career": "Expedition Leader, Rescue Guide (€2,500–€7,500/mo)"},
    {"id": "via-ferrata", "category": "Land & Mountain", "name": "Via Ferrata", "icon": "🪜", "level": "Easy → Moderate", "trial_eur": 55, "learn_eur": 300, "master_eur": 1800, "cert": "Alpine Club Guide", "cert_steps": "Lanyard clipping → progress grades K1–K6.", "destinations": "Dolomites (Italy), Interlaken (Switzerland), Banff (Canada)", "career": "Via Ferrata Guide (€1,800–€3,800/mo)"},
    {"id": "mountain-biking", "category": "Land & Mountain", "name": "Mountain Biking (Enduro/DH)", "icon": "🚵", "level": "Easy → Thrill", "trial_eur": 55, "learn_eur": 360, "master_eur": 2400, "cert": "PMBIA · BICP", "cert_steps": "Trail skills → drops/jumps → Level 1–2 Instructor.", "destinations": "Whistler (Canada), Queenstown (NZ), Morzine (France), Manali (India)", "career": "MTB Coach, Park Guide (€1,800–€4,200/mo)"},
    {"id": "caving", "category": "Land & Mountain", "name": "Caving / Spelunking", "icon": "🔦", "level": "Moderate", "trial_eur": 50, "learn_eur": 340, "master_eur": 2200, "cert": "NSS · BCA Cave Leader", "cert_steps": "Horizontal cave → SRT ropes → Cave Leader.", "destinations": "Phong Nha (Vietnam), Meghalaya (India), Waitomo (NZ)", "career": "Caving Guide, Rescue Volunteer (€1,500–€3,500/mo)"},
    {"id": "trekking", "category": "Land & Mountain", "name": "Multi-Day Trekking", "icon": "🥾", "level": "Easy → Moderate", "trial_eur": 40, "learn_eur": 250, "master_eur": 1900, "cert": "WFR · Trek Leader", "cert_steps": "3-day hikes → navigation & altitude safety.", "destinations": "Annapurna (Nepal), Patagonia (Chile), Inca Trail (Peru), Tour du Mont Blanc", "career": "Trek Leader, Eco-Tour Guide (€1,500–€4,000/mo)"},
    {"id": "bungee", "category": "Land & Mountain", "name": "Bungee Jumping", "icon": "🎢", "level": "Thrill", "trial_eur": 80, "learn_eur": 600, "master_eur": 2500, "cert": "EN 12572 / AS/NZS 5848 Rigging", "cert_steps": "No jumper license; height-safety & rigging for staff.", "destinations": "Rishikesh (India), Pokhara (Nepal), Queenstown (NZ), Verzasca Dam", "career": "Jump Master, Safety Officer (€1,800–€4,000/mo)"},
    {"id": "horseback", "category": "Land & Mountain", "name": "Horseback Riding Trails", "icon": "🐎", "level": "Easy → Moderate", "trial_eur": 45, "learn_eur": 380, "master_eur": 2600, "cert": "BHS · PATH Intl", "cert_steps": "Beginner trail → trotting/canter → Trail Guide.", "destinations": "Mongolia, Patagonia, Iceland, Cappadocia, Rajasthan (India)", "career": "Riding Instructor, Trail Guide (€1,400–€3,400/mo)"},
    {"id": "desert-safari", "category": "Land & Mountain", "name": "Desert Safari & Sandboarding", "icon": "🏜️", "level": "Easy → Moderate", "trial_eur": 60, "learn_eur": 350, "master_eur": 1800, "cert": "4x4 Off-Road Recovery License", "cert_steps": "Dune ride → sand-driving clinic → licensed driver.", "destinations": "Dubai (UAE), Jaisalmer (India), Huacachina (Peru), Sahara", "career": "Safari Driver, Camp Host (€1,600–€3,600/mo)"},
    {"id": "atv", "category": "Land & Mountain", "name": "ATV & 4x4 Overlanding", "icon": "🚙", "level": "Easy → Moderate", "trial_eur": 65, "learn_eur": 400, "master_eur": 2400, "cert": "Driver license + Off-road cert", "cert_steps": "Trail ride → winch & recovery → Expedition Guide.", "destinations": "Moab (USA), Cappadocia (Turkey), Bali, Namibia", "career": "Overland Guide (€1,800–€4,000/mo)"},
    {"id": "moto-touring", "category": "Land & Mountain", "name": "Adventure Motorcycle Touring", "icon": "🏍️", "level": "Moderate", "trial_eur": 85, "learn_eur": 550, "master_eur": 3000, "cert": "International Motorcycle License (IDP)", "cert_steps": "Street license → off-road ADV course → Tour Guide.", "destinations": "Leh-Ladakh (India), Ha Giang Loop (Vietnam), Dolomites", "career": "Moto Tour Guide (€1,800–€4,500/mo)"},
    {"id": "wildlife-safari", "category": "Land & Mountain", "name": "Wildlife & Jungle Safari", "icon": "🦁", "level": "Easy", "trial_eur": 95, "learn_eur": 850, "master_eur": 4500, "cert": "FGASA Field Guide · Naturalist", "cert_steps": "Ranger course → wildlife tracking & safety exam.", "destinations": "Serengeti, Maasai Mara, Jim Corbett/Ranthambore (India), Kruger", "career": "Safari Ranger, Naturalist (€1,800–€4,500/mo)"},
    {"id": "volcano", "category": "Land & Mountain", "name": "Volcano Trekking", "icon": "🌋", "level": "Moderate", "trial_eur": 65, "learn_eur": 420, "master_eur": 2500, "cert": "Local Volcano Guide + First Aid", "cert_steps": "Sunrise ascent → terrain & gas safety.", "destinations": "Mount Batur (Bali), Acatenango (Guatemala), Etna (Italy)", "career": "Volcano Guide (€1,400–€3,200/mo)"},
    {"id": "slacklining", "category": "Land & Mountain", "name": "Slacklining & Highlining", "icon": "🤸", "level": "Moderate → Extreme", "trial_eur": 30, "learn_eur": 240, "master_eur": 1600, "cert": "ISA Slackline Association", "cert_steps": "Low lines → waterlines → highline rigging.", "destinations": "Yosemite (USA), Moab (USA), Monte Piana (Italy)", "career": "Rigging Specialist, Coach (€1,500–€3,500/mo)"},
    {"id": "camping", "category": "Land & Mountain", "name": "Wild Camping & Stargazing", "icon": "🌌", "level": "Easy → Moderate", "trial_eur": 30, "learn_eur": 220, "master_eur": 1500, "cert": "Leave No Trace · WFA · Bushcraft", "cert_steps": "Shelter, fire safety & night-sky basics.", "destinations": "Atacama (Chile), Spiti Valley (India), Aoraki (NZ), Joshua Tree", "career": "Survival / Astro-Tourism Guide (€1,500–€3,500/mo)"},
    {"id": "archery", "category": "Land & Mountain", "name": "Outdoor Archery", "icon": "🏹", "level": "Easy", "trial_eur": 25, "learn_eur": 220, "master_eur": 1500, "cert": "World Archery / USA Archery", "cert_steps": "Safety intro → form → Level 1–2 Instructor.", "destinations": "Bhutan, Scotland (UK), Kyoto (Japan), Colorado (USA)", "career": "Archery Coach (€1,400–€3,000/mo)"},
    {"id": "parkour", "category": "Land & Mountain", "name": "Parkour & Freerunning", "icon": "🏃", "level": "Moderate", "trial_eur": 25, "learn_eur": 260, "master_eur": 1800, "cert": "ADAPT · WFPF", "cert_steps": "Landing & vaults → flow → ADAPT Level 1 Coach.", "destinations": "Paris/Lisses (France), London (UK), Tokyo (Japan)", "career": "Parkour Coach, Stunt Performer (€1,600–€4,500/mo)"},
    {"id": "aurora", "category": "Land & Mountain", "name": "Northern Lights (Aurora)", "icon": "🌠", "level": "Easy", "trial_eur": 110, "learn_eur": 450, "master_eur": 2200, "cert": "Winter Driver + Night Photo", "cert_steps": "KP forecasting, cold safety & long-exposure photo.", "destinations": "Tromsø (Norway), Rovaniemi (Finland), Reykjavik (Iceland)", "career": "Aurora Guide (€2,000–€4,500/mo seasonal)"},
    {"id": "whale-watching", "category": "Land & Mountain", "name": "Whale Watching Expeditions", "icon": "🐋", "level": "Easy", "trial_eur": 65, "learn_eur": 480, "master_eur": 3200, "cert": "Marine Naturalist · STCW", "cert_steps": "STCW safety → marine guiding.", "destinations": "Húsavík (Iceland), Mirissa (Sri Lanka), Hermanus (South Africa)", "career": "Marine Guide, Naturalist (€1,800–€4,200/mo)"},
]


def build_custom_adventure(query: str) -> dict:
    name = query.strip().title()
    q = query.strip().lower()
    is_air = any(w in q for w in ("fly", "glide", "wing", "balloon", "heli", "jump", "sky", "air"))
    is_water = any(w in q for w in ("dive", "swim", "surf", "sail", "kayak", "boat", "wake", "paddle", "snorkel", "raft", "water", "jet"))
    is_snow = any(w in q for w in ("ski", "snow", "ice", "glacier", "polar", "sled"))
    return {
        "id": f"custom-{q.replace(' ', '-')}",
        "category": "Custom",
        "name": name,
        "icon": "🪂" if is_air else ("❄️" if is_snow else ("🌊" if is_water else "🧭")),
        "level": "Custom Recommendation",
        "trial_eur": 150 if is_air else (110 if is_snow else (65 if is_water else 55)),
        "learn_eur": 1200 if is_air else (700 if is_snow else (420 if is_water else 380)),
        "master_eur": 6500 if is_air else (4200 if is_snow else (2800 if is_water else 2500)),
        "cert": "National Sport Federation / Recognized Safety & Instructor License",
        "cert_steps": f"Guided trial → beginner safety course → supervised hours → official {name} guide/instructor license.",
        "destinations": (
            "Interlaken (Switzerland), Queenstown (NZ), Bir Billing (India), Cappadocia (Turkey)" if is_air
            else "Chamonix (France), Niseko (Japan), Gulmarg (India), Bansko (Bulgaria)" if is_snow
            else "Bali (Indonesia), Koh Tao (Thailand), Goa/Andamans (India), Algarve (Portugal)" if is_water
            else "Chamonix (France), Queenstown (NZ), Rishikesh (India), Moab (USA)"
        ),
        "career": f"Certified {name} Guide, Instructor, Tour Operator, or Creator.",
    }
