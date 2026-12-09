"""Disease guide text and interface strings."""

# condition (lower case, as shown by split_name) -> (cause, symptoms, spread)
GUIDE = {
    "apple scab": ("Fungus", "Olive-green to brown velvety spots on leaves; scabby spots on fruit.",
                   "Spores from fallen infected leaves in cool, wet spring weather."),
    "black rot": ("Fungus", "Brown circular leaf spots with dark edges, later tiny black dots; "
                  "fruit shrivels into hard black mummies.",
                  "Spores from mummified fruit and infected wood in warm, wet weather."),
    "cedar apple rust": ("Fungus", "Bright yellow-orange spots on the upper leaf surface.",
                         "Needs a nearby juniper or cedar tree as its other host."),
    "powdery mildew": ("Fungus", "White powdery coating on the leaf surface; leaves may curl.",
                       "Airborne spores; favoured by warm days, humid air and crowded plants."),
    "cercospora leaf spot gray leaf spot": (
        "Fungus", "Narrow, rectangular tan-grey spots running between the leaf veins.",
        "Survives on crop residue; favoured by warm, humid weather."),
    "common rust": ("Fungus", "Small cinnamon-brown powdery pustules on both leaf surfaces.",
                    "Wind-borne spores carried over long distances."),
    "northern leaf blight": ("Fungus", "Long cigar-shaped grey-green to tan lesions on leaves.",
                             "Survives on crop residue; favoured by moderate temperatures and humidity."),
    "esca (black measles)": ("Fungal complex", "Tiger-stripe yellow or red patches between veins; "
                             "dark spots on berries.",
                             "A wood disease of older vines, entering through pruning wounds."),
    "leaf blight (isariopsis leaf spot)": (
        "Fungus", "Irregular dark brown spots on leaves; heavy infection causes early leaf fall.",
        "Spores spread by wind and rain in warm, humid conditions."),
    "haunglongbing (citrus greening)": (
        "Bacterium", "Blotchy yellow mottling that differs on each side of the midrib; "
        "small, lopsided, bitter fruit.",
        "Spread by the Asian citrus psyllid insect and by infected plant material."),
    "bacterial spot": ("Bacteria", "Small dark, water-soaked spots that turn brown, often with a "
                       "yellow halo.", "Splashing water, infected seed and handling wet plants."),
    "early blight": ("Fungus", "Brown spots with concentric rings (like a target), starting on "
                     "older leaves.", "Spores in soil and debris; favoured by warm, alternating "
                     "wet and dry spells."),
    "late blight": ("Water mold (fungus-like)", "Large dark, water-soaked blotches; white fuzzy "
                    "growth underneath in humid weather.",
                    "Spreads very fast in cool, wet weather by wind and rain."),
    "leaf scorch": ("Fungus", "Purple-red spots with pale centres that merge, making leaves look "
                    "scorched.", "Spores splashed by rain from old infected leaves."),
    "leaf mold": ("Fungus", "Pale yellow spots on the upper leaf, olive-grey velvety mold below.",
                  "High humidity and poor airflow, especially in greenhouses."),
    "septoria leaf spot": ("Fungus", "Many small round spots with dark borders and grey centres, "
                           "usually on lower leaves first.",
                           "Rain splash from infected debris in warm, wet weather."),
    "spider mites two-spotted spider mite": (
        "Mite (pest)", "Fine pale speckling, bronzing and thin webbing on the underside of leaves.",
        "Hot, dry weather; mites spread on wind, clothing and tools."),
    "target spot": ("Fungus", "Brown spots with concentric rings and a yellow halo.",
                    "Warm, humid weather and dense foliage."),
    "tomato yellow leaf curl virus": ("Virus", "Leaves curl upward and turn yellow; plants stay "
                                      "stunted with few fruit.", "Spread by whiteflies."),
    "tomato mosaic virus": ("Virus", "Mottled light and dark green mosaic pattern; distorted, "
                            "narrow leaves.", "Touch, contaminated tools and infected seed."),
    "healthy": ("None", "Even green colour with no spots, mold or curling.", "Not applicable."),
}

STRINGS = {
    "en": {
        "subtitle": "A leaf disease checker that tells you when it isn't sure.",
        "upload": "Upload a photo", "camera": "Use camera",
        "tip": "Photograph one leaf, close up, in daylight.",
        "your_photo": "Your photo",
        "heatmap": "Where the model looked (warmer = more influence)",
        "not_sure": "Not sure",
        "not_sure_hint": "Try a closer, sharper photo of a single leaf, or ask an expert.",
        "what_to_do": "What to do", "closest": "Closest matches", "confidence": "Confidence",
        "crop": "Crop (choose it if you know it)", "auto": "Auto-detect",
        "disclaimer": "General guidance only, not a substitute for an agronomist.",
        "no_advice": "No advice is shown for an uncertain result.",
        "add_log": "Add to scouting log", "added": "Added to the scouting log.",
    },
    "hi": {
        "subtitle": "पत्ती की बीमारी जाँचने वाला टूल, जो पक्का न होने पर साफ़ बता देता है।",
        "upload": "फ़ोटो अपलोड करें", "camera": "कैमरा इस्तेमाल करें",
        "tip": "एक पत्ती की नज़दीक से, दिन की रोशनी में फ़ोटो लें।",
        "your_photo": "आपकी फ़ोटो",
        "heatmap": "मॉडल ने कहाँ देखा (ज़्यादा गर्म रंग = ज़्यादा असर)",
        "not_sure": "पक्का नहीं",
        "not_sure_hint": "एक पत्ती की ज़्यादा पास और साफ़ फ़ोटो लें, या किसी विशेषज्ञ से पूछें।",
        "what_to_do": "क्या करें", "closest": "सबसे मिलते-जुलते नतीजे", "confidence": "भरोसा",
        "crop": "फसल (पता हो तो चुनें)", "auto": "अपने-आप पहचानें",
        "disclaimer": "यह सामान्य सलाह है, कृषि विशेषज्ञ का विकल्प नहीं।",
        "no_advice": "अनिश्चित नतीजे के लिए सलाह नहीं दिखाई जाती।",
        "add_log": "स्काउटिंग लॉग में जोड़ें", "added": "स्काउटिंग लॉग में जुड़ गया।",
    },
}
