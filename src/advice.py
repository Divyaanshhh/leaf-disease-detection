"""General, non-dosage care guidance by disease type, in English and Hindi."""
ADVICE = {
    "fungal": {
        "en": ["Remove and destroy badly affected leaves.",
               "Water at the base and keep leaves dry.",
               "Space plants so air can move between them.",
               "Ask a local agriculture officer which fungicide, if any, is approved."],
        "hi": ["बुरी तरह प्रभावित पत्तियों को हटाकर नष्ट कर दें।",
               "पानी पौधे की जड़ में दें और पत्तियों को सूखा रखें।",
               "पौधों के बीच पर्याप्त दूरी रखें ताकि हवा आ-जा सके।",
               "कौन-सा फफूंदनाशक (यदि ज़रूरी हो) मान्य है, यह स्थानीय कृषि अधिकारी से पूछें।"]},
    "bacterial": {
        "en": ["Remove affected leaves and avoid handling wet plants.",
               "Clean tools between plants.",
               "Use disease-free seed and rotate crops.",
               "Ask a local agriculture officer before spraying anything."],
        "hi": ["प्रभावित पत्तियाँ हटाएँ और गीले पौधों को न छुएँ।",
               "एक पौधे से दूसरे पर जाने से पहले औज़ार साफ़ करें।",
               "रोग-मुक्त बीज का उपयोग करें और फसल चक्र अपनाएँ।",
               "कुछ भी छिड़कने से पहले स्थानीय कृषि अधिकारी से सलाह लें।"]},
    "viral": {
        "en": ["Isolate or remove infected plants, as viral infections are generally not curable.",
               "Control the insects that spread it and remove weeds nearby.",
               "Wash hands and tools after touching infected plants.",
               "Plant resistant varieties next season."],
        "hi": ["संक्रमित पौधों को अलग करें या हटा दें, क्योंकि विषाणु रोग आमतौर पर ठीक नहीं होते।",
               "रोग फैलाने वाले कीटों पर नियंत्रण रखें और आसपास के खरपतवार हटाएँ।",
               "संक्रमित पौधे छूने के बाद हाथ और औज़ार धोएँ।",
               "अगले मौसम में रोग-प्रतिरोधी किस्में लगाएँ।"]},
    "pest": {
        "en": ["Check the underside of leaves.",
               "Rinse off mites with water and remove heavily infested leaves.",
               "Avoid unnecessary insecticides, which can kill natural predators."],
        "hi": ["पत्तियों की निचली सतह देखें।",
               "पानी से माइट्स धो दें और ज़्यादा प्रभावित पत्तियाँ हटा दें।",
               "अनावश्यक कीटनाशकों से बचें, वे लाभकारी कीटों को भी मार देते हैं।"]},
    "healthy": {
        "en": ["No disease detected. Keep checking leaves every week.",
               "Water at the base and avoid over-fertilising."],
        "hi": ["कोई रोग नहीं मिला। हर हफ़्ते पत्तियाँ जाँचते रहें।",
               "पानी जड़ में दें और ज़्यादा खाद न डालें।"]},
    "greening": {
        "en": ["Report suspected citrus greening to your agriculture department.",
               "There is no cure; confirm with a lab before removing trees.",
               "Control the psyllid insects that spread it."],
        "hi": ["संदिग्ध सिट्रस ग्रीनिंग की सूचना कृषि विभाग को दें।",
               "इसका इलाज नहीं है; पेड़ हटाने से पहले प्रयोगशाला से पुष्टि कराएँ।",
               "इसे फैलाने वाले सिल्लिड कीटों पर नियंत्रण रखें।"]},
}


def advice_kind(name: str) -> str:
    condition = name.split("___")[1].lower()
    if "healthy" in condition:
        return "healthy"
    if "virus" in condition:
        return "viral"
    if "mite" in condition:
        return "pest"
    if "greening" in condition:
        return "greening"
    if "bacterial" in condition:
        return "bacterial"
    return "fungal"


def advice_for(name: str, lang: str = "en"):
    return ADVICE[advice_kind(name)][lang]
