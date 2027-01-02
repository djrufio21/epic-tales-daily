"""How the Short narrator says Indian and Sanskrit words.

Each word maps to IPA sounds, written the way the word is said in India
(Sanskrit form, final "a" kept, as on screen). The narrator speaks these
sounds directly instead of guessing from English spelling.

Sound guide for adding words:
  ʌ  short a (as in "but")      aː long aa       ə  light a
  ɪ  short i     iː long ee     ʊ  short u       uː long oo
  eː long e      oː long o      ɛː ai            ɔː au
  t d  soft (teeth) t and d     ʈ ɖ  hard (tongue curled) t and d
  ɳ  hard n      ʂ  hard sh     ɾ  tapped r      ʋ  Indian v/w
  ʰ  after a sound adds breath: tʰ th, dʰ dh, bʰ bh, ɡʰ gh, ʈʰ hard th
  ʧ  ch          ʤ  j           ˈ  goes before the stressed part

New names: add them here when an episode introduces them (see CLAUDE.md).
"""
import re

IPA = {
    # Books and places
    "Ramayana": "ɾaːmˈaːjəɳə", "Mahabharata": "məhaːbʰˈaːɾətə", "Sanskrit": "sˈʌnskɾɪt",
    "Ayodhya": "əjˈoːdʰjaː", "Sarayu": "sˈʌɾəjuː", "Mithila": "mˈɪtʰɪlaː", "Ganga": "ɡˈʌŋɡaː",
    "Himalaya": "hɪmˈaːləjə", "Vishala": "ʋɪʃˈaːlaː", "Siddhashrama": "sˈɪddʰaːʃɾəmə",
    "Bhagirathi": "bʰəɡˈiːɾətʰiː", "Mahendra": "məhˈeːndɾə", "Sankashya": "sˈaːŋkaːʃjə", "Kanda": "kˈaːɳɖə", "Lanka": "lˈʌŋkaː",
    "Kekaya": "kˈeːkəjə",
    "Manthara": "mˈʌntʰəɾaː", "Saraswati": "səɾˈʌsʋətiː", "Tulsidas": "tʊlsiːdˈaːs",
    "Ramcharitmanas": "ɾaːmʧəɾɪtmˈaːnəs", "Shankaracharya": "ʃʌŋkəɾaːʧˈaːɾjə", "Adi": "ˈaːdiː",
    "Vivekananda": "ʋɪʋeːkaːnˈʌndə", "Vivekachudamani": "ʋɪʋeːkəʧuːɖaːmˈʌɳiː",
    # Royal family
    "Dasharatha": "dˈʌʃəɾətʰə", "Kausalya": "kˈɔːsəljaː", "Kaikeyi": "kˈɛːkeːjiː",
    "Sumitra": "sʊmˈɪtɾaː", "Rama": "ɾˈaːmə", "Lakshmana": "lˈʌkʃməɳə", "Bharata": "bʰˈʌɾətə",
    "Shatrughna": "ʃətɾˈʊɡʰnə", "Sita": "sˈiːtaː", "Janaka": "ʤˈʌnəkə", "Urmila": "ˈʊɾmɪlaː",
    "Mandavi": "mˈaːɳɖəʋiː", "Manthara": "mˈʌntʰəɾaː", "Shrutakirti": "ʃɾʊtəkˈiːɾtiː", "Kushadhvaja": "kʊʃədʰʋˈʌʤə",
    "Yudhajit": "jʊdʰaːʤˈɪt", "Narayana": "naːɾˈaːjəɳə",
    # Sages and teachers
    "Vasishtha": "ʋəsˈɪʂʈʰə", "Vishvamitra": "ʋɪʃʋaːmˈɪtɾə", "Gautama": "ɡˈɔːtəmə",
    "Ahalya": "əhˈʌljaː", "Shatananda": "ʃətaːnˈʌndə", "Kapila": "kˈʌpɪlə",
    "Valmiki": "ʋaːlmˈiːkiː", "Vyasa": "ʋjˈaːsə", "Parashurama": "pəɾəʃʊɾˈaːmə",
    "Vamadeva": "ʋaːmədˈeːʋə", "Sumantra": "sʊmˈʌntɾə", "Jamadagni": "ʤəmˈʌdəɡnɪ",
    # Kings of old
    "Sagara": "sˈʌɡəɾə", "Bhagiratha": "bʰəɡˈiːɾətʰə", "Devarata": "deːʋəɾˈaːtə",
    # Gods and divine beings
    "Shiva": "ʃˈɪʋə", "Vishnu": "ʋˈɪʂɳʊ", "Brahma": "bɾˈʌhmaː", "Indra": "ˈɪndɾə",
    "Vamana": "ʋˈaːmənə", "Hanuman": "hˈʌnʊmaːn", "Pinaka": "pɪnˈaːkə", "Varuna": "ʋˈʌɾʊɳə",
    # Demons
    "Tataka": "tˈaːʈəkaː", "Maricha": "maːɾˈiːʧə", "Subahu": "sʊbˈaːhʊ", "Ravana": "ɾˈaːʋəɳə",
    # Mantras and weapons
    "Bala": "bˈʌlaː", "Atibala": "ˈʌtɪbəlaː", "Manava": "mˈaːnəʋə",
    "Atithi": "ˈʌtɪtʰɪ", "Devo": "dˈeːʋoː", "Bhava": "bʰˈʌʋə",
    # Values
    "Shraddha": "ʃɾˈʌddʰaː", "Vinaya": "ʋˈɪnəjə", "Satya": "sˈʌtjə", "Dharma": "dʰˈʌɾmə",
    "Kritajnata": "kɾɪtˈʌɡjətaː", "Kartavya": "kˈʌɾtəʋjə", "Shravana": "ʃɾˈʌʋəɳə",
    "Karuna": "kˈʌɾʊɳaː", "Dhairya": "dʰˈɛːɾjə", "Mangala": "mˈʌŋɡələ", "Kutumba": "kʊʈˈʊmbə",
    "Shanti": "ʃˈaːntiː", "Seva": "sˈeːʋaː", "Kshama": "kʃˈʌmaː",
    "Sadachara": "sədaːʧˈaːɾə", "Viveka": "ʋɪʋˈeːkə",
    "Sadachara": "sədaːʧˈaːɾə", "Viveka": "ʋɪʋˈeːkə",
    # Everyday words
    "Vedas": "ʋˈeːdəz", "guru": "ɡˈʊɾʊ", "gurus": "ɡˈʊɾʊz", "ashram": "ˈaːʃɾəm",
    "astra": "ˈʌstɾə", "astras": "ˈʌstɾəz", "deva": "dˈeːʋə", "devas": "dˈeːʋəz",
    "mantra": "mˈʌntɾə", "mantras": "mˈʌntɾəz", "rakshasa": "ɾˈaːkʃəsə",
    "rakshasas": "ɾˈaːkʃəsəz", "rakshasi": "ɾˈaːkʃəsiː", "rishi": "ɾˈɪʃiː",
    "rishis": "ɾˈɪʃiːz", "brahmana": "bɾˈaːhməɳə", "brahmanas": "bɾˈaːhməɳəz", "tapas": "tˈʌpəs", "yajna": "jˈʌɡjə", "puja": "pˈuːʤaː",
    "yuvaraja": "jʊʋəɾˈaːʤə", "kusha": "kˈʊʃə", "vrata": "ʋɾˈʌtə", "Maryada": "mˈʌɾjaːdaː",
    "Purushottama": "pʊɾʊʃˈoːttəmə", "Rajya": "ɾˈaːʤjə", "Navami": "nˈʌʋəmiː",
    "Pratijna": "pɾətˈɪɡjaː", "Pratihari": "pɾətiːhˈaːɾiː", "Vachana": "ʋˈʌʧənə", "Sakshi": "sˈaːkʃiː",
    "Dandaka": "dˈʌɳɖəkə", "Valkala": "ʋˈʌlkələ", "Ikshvaku": "ɪkʃʋˈaːkʊ", "Raghu": "ɾˈʌɡʰʊ", "Harishchandra": "həɾɪʃʧˈʌndɾə", "Agni": "ˈʌɡnɪ",
    "Krodhagara": "kɾoːdʰˈaːɡaːɾə", "Vara": "ʋˈʌɾə", "asura": "ˈʌsʊɾə", "asuras": "ˈʌsʊɾəz", "ananda": "aːnˈʌndə",
    "Samata": "sˈʌmətaː", "Samatvam": "səmˈʌtʋəm", "Evam": "ˈeːʋəm", "astu": "ˈʌstʊ", "Chhatra": "ʧʰˈʌtɾə",
    "Pradakshina": "pɾədˈʌkʂɪɳaː", "Jata": "ʤˈʌʈaː", "Svastyayana": "sʋəstjˈʌjənə", "Krishna": "kɾˈɪʂɳə", "Arjuna": "ˈʌɾʤʊnə",
    "Bhagavad": "bʰˈʌɡəʋəd", "Gita": "ɡˈiːtaː", "uchyate": "ˈʊʧjəteː",
    "Nishtha": "nˈɪʂʈʰaː", "Saptapadi": "səptəpˈʌdiː", "Sahadharmini": "səhədʰˈʌɾmɪɳiː", "Dana": "dˈaːnə",
    "Kanda": "kˈʌndə", "mula": "mˈuːlə", "phala": "pʰˈʌlə", "Darbar": "dˈʌɾbaːɾ", "Parivar": "pəɾɪʋˈaːɾ",
    "Tyaga": "tjˈaːɡə", "Ratha": "ɾˈʌtʰə", "Vanavasa": "ʋənəʋˈaːsə", "Tamasa": "tˈʌməsaː", "Ramlila": "ɾaːmlˈiːlaː",
    "Dussehra": "dʊʃˈʃeːɾaː", "Krauncha": "kɾˈɔːɲʧə",
    "Guha": "ɡˈʊhə", "Nishada": "nɪʂˈaːdə", "Nishadraj": "nɪʂaːdɾˈaːʤ", "Shringaverapura": "ʃɾɪŋɡəʋeːɾəpˈʊɾə",
    "Shringverpur": "ʃɾɪŋɡəʋeːɾpˈʊɾ", "Kosala": "kˈoːsələ", "Maitri": "mˈɛːtɾiː", "Ingudi": "ˈɪŋɡʊdiː", "Nauka": "nˈɔːkaː",
    "Vedashruti": "ʋeːdəʃɾˈʊtiː", "Gomati": "ɡˈoːmətiː", "kevat": "kˈeːʋəʈ", "Maiya": "mˈʌɪjaː", "aarti": "ˈaːɾtiː",
    "Prayag": "pɾəjˈaːɡ", "Prayagraj": "pɾəjaːɡɾˈaːʤ", "Bharadvaja": "bʰəɾədʋˈaːʤə",
    "Yamuna": "jˈʌmʊnaː", "Shyama": "ʃjˈaːmaː", "Satsanga": "sətsˈʌŋɡə", "Sangam": "sˈʌŋɡəm", "Ashrama": "ˈaːʃɾəmə", "Arghya": "ˈʌɾɡʰjə", "Vata": "ʋˈʌʈə", "Triveni": "tɾɪʋˈeːɳiː", "Sarasvati": "sˈʌɾəsʋətiː", "Kumbh": "kˈʊmbʰ", "Mela": "mˈeːlaː", "Akshayavat": "əkʂəjəʋˈʌʈ", "Purnima": "pˈuːɾɳɪmaː", "Chitrakuta": "ʧɪtɾəkˈuːʈə", "Chitrakoot": "ʧɪtɾəkˈuːʈ", "Mandakini": "məndˈaːkɪniː", "Santosha": "səntˈoːʂə", "Parnashala": "pəɾɳəʃˈaːlaː", "Griha": "ɡɾˈɪhə", "pravesha": "pɾəʋˈeːʃə", "Kamadgiri": "kaːmədɡˈɪɾiː", "Ramghat": "ɾaːmɡʰˈaːʈ", "Deepdan": "diːpdˈaːn", "Puja": "pˈuːʤaː", "Niyama": "nɪjˈʌmə", "niyamas": "nɪjˈʌməz", "Patanjali": "pətˈʌɲʤəliː", "Titiksha": "tɪtˈɪkʂaː", "titikshasva": "tɪtɪkʂˈʌsʋə", "tams": "tˈaːn", "Mantri": "mˈʌntɾiː", "Sarathi": "sˈaːɾətʰiː", "Sandesha": "səndˈeːʃə", "Pranam": "pɾəɳˈaːm", "Pashchattapa": "pəʃʧaːtˈtaːpə", "Shravan": "ʃɾˈʌʋəɳ", "Kumar": "kʊmˈaːɾ", "Karma": "kˈʌɾmə", "Shabdavedhi": "ʃəbdəʋˈeːdʰiː", "Tapasvi": "təpˈʌsʋiː", "Prayashchitta": "pɾaːjəʃʧˈɪttə", "Nyaya": "njˈaːjə", "Duta": "dˈuːtə", "Tarpana": "tˈʌɾpəɳə", "Pitru": "pˈɪtɾʊ", "Paksha": "pˈʌkʂə", "Koodalmanikyam": "kuːɖəlmaːɳˈɪkjəm", "Irinjalakuda": "ɪɾɪɲʤaːləkˈʊɖə", "Kerala": "kˈeːɾələ", "Bhakti": "bʰˈʌktiː", "Sena": "sˈeːnaː", "Dhvaja": "dʰʋˈʌʤə", "Gaya": "ɡˈʌjaː", "Dasya": "dˈaːsjə", "Paduka": "pˈaːdʊkaː", "padukas": "pˈaːdʊkaːz", "Simhasana": "sɪmhˈaːsənə", "Nandigrama": "nəndɪɡɾˈaːmə", "Nandigram": "nəndɪɡɾˈaːm", "Pratinidhi": "pɾətɪnˈɪdʰiː", "Guru": "ɡˈʊɾuː", "Bharat": "bʰˈʌɾət", "Milap": "mɪlˈaːp", "Nati": "nˈʌʈiː", "Imli": "ˈɪmliː", "Varanasi": "ʋaːɾˈaːɳəsiː", "Atri": "ˈʌtɾiː", "Anasuya": "ənˈʌsuːjaː", "Adara": "ˈaːdəɾə", "Khara": "kʰˈʌɾə", "Saptarishi": "səptəɾˈɪʂiː", "Dattatreya": "dəttˈaːtɾeːjə", "Datta": "dˈʌttə", "Jayanti": "ʤəjˈʌntiː", "Margashirsha": "maːɾɡəʃˈiːɾʂə", "Ashirvada": "aːʃiːɾʋˈaːdə", "Mala": "mˈaːlaː", "jeete": "ʤˈiːteː", "raho": "ɾˈʌhoː", "Puranas": "pʊɾˈaːɳəz", "Vat": "ʋˈʌʈ", "Viradha": "ʋɪɾˈaːdʰə", "Abhaya": "əbʰˈʌjə", "Tumburu": "tˈʊmbʊɾuː", "Kubera": "kʊbˈeːɾə", "Sharabhanga": "ʃəɾəbʰˈʌŋɡə", "Gandharva": "ɡəndʰˈʌɾʋə", "Vara": "ʋˈʌɾə", "Mudra": "mˈʊdɾaː", "Dandakaranya": "dəɳɖəkˈaːɾəɳjə", "Chhattisgarh": "ʧʰəttiːsɡˈʌɽʰ", "Odisha": "oːɽˈiːʃaː", "Vedic": "ʋˈeːdɪk", "Sutikshna": "sʊtˈiːkʂɳə", "Brahmaloka": "bɾəhməlˈoːkə", "Deva": "dˈeːʋə", "Mauna": "mˈəʊnə", "Ekadashi": "eːkˈaːdəʃiː", "Sharbhang": "ʃəɾbʰˈʌŋɡ", "Satna": "sˈʌtnaː", "Madhya": "mˈʌdʰjə", "Pradesh": "pɾədˈeːʃ",
    "Raksha": "ɾˈʌkʂaː", "Bandhan": "bˈʌndʰən", "Rakhi": "ɾˈaːkʰiː", "rakhis": "ɾˈaːkʰiːz", "Ahimsa": "əhˈɪmsaː", "Rishi": "ɾˈɪʂiː", "Kshatriya": "kʂˈʌtɾɪjə", "Agastya": "əɡˈʌstjə",
    "Sadhana": "sˈaːdʰənaː", "Tapas": "tˈʌpəs", "Apsara": "ˈʌpsəɾaː", "Apsaras": "ˈʌpsəɾaːz", "Mandakarni": "maːɳɖəkˈʌɾɳiː", "Dharmabhrit": "dʰəɾməbʰɾˈɪt", "Panchapsaras": "pəɲʧˈʌpsəɾəs", "Sandhya": "sˈʌndʰjaː", "Vandana": "ʋˈʌndənə", "Gayatri": "ɡˈaːjətɾiː", "Surya": "sˈuːɾjə", "Abhyasa": "əbʰjˈaːsə", "Vairagya": "ʋɛːɾˈaːɡjə",
    "Jnana": "ɡjˈaːnə", "Vishvakarma": "ʋɪʃʋəkˈʌɾmaː", "Vindhya": "ʋˈɪndʰjə", "Ilvala": "ˈɪlʋələ", "Vatapi": "ʋaːtˈaːpiː", "Panchavati": "pəɲʧəʋˈʌʈiː", "Godavari": "ɡoːdˈaːʋəɾiː", "Aditya": "aːdˈɪtjə", "Hridayam": "ɦɾˈɪdəjəm",
    "Jatayu": "ʤəʈˈaːjʊ", "Sammana": "sˈʌmmaːnə", "Vishrava": "ʋɪʃɾˈʌʋaː", "Antyeshti": "əntjˈeːʂʈiː", "Sneha": "snˈeːɦə", "Aruna": "ˈʌɾʊɳə", "Garuda": "ɡˈʌɾʊɖə", "Sampati": "sˈʌmpaːtiː", "Shyeni": "ʃjˈeːniː", "Gridhra": "ɡɾˈɪdʰɾə", "Mitra": "mˈɪtɾə", "Rakshaka": "ɾˈʌkʂəkə", "Arunodaya": "əɾʊɳoːdˈʌjə", "Lepakshi": "leːpˈaːkʂiː", "Chadayamangalam": "ʧəɖəjəmˈʌŋɡələm", "vahana": "ʋˈaːɦənə", "bhakta": "bʰˈʌktə",
    "Kabandha": "kəbˈʌndʰə", "Margadarshana": "maːɾɡədˈʌɾʃənə", "Sthulashira": "stʰuːləʃˈɪɾaː", "Pampa": "pˈʌmpaː", "Rishyamuka": "ɾɪʂjəmˈuːkə", "Rishyamukha": "ɾɪʂjəmˈuːkʰə", "Sugriva": "sʊɡɾˈiːʋə", "Vanara": "ʋˈaːnəɾə", "vanara": "ʋˈaːnəɾə", "Shapa": "ʃˈaːpə", "Vimana": "ʋɪmˈaːnə", "Brihadaranyaka": "bɾɪɦədaːɾˈʌɳjəkə", "Asato": "əsˈʌtoː", "sadgamaya": "sədɡəmˈʌjə", "tamaso": "təmˈʌsoː", "jyotirgamaya": "ʤjoːtɪɾɡəmˈʌjə", "Hampi": "ɦˈʌmpiː", "Sarovar": "səɾˈoːʋəɾ", "Shabari": "ʃˈʌbəɾiː",
    "Matanga": "mətˈʌŋɡə", "Navadha": "nˈʌʋədʰaː", "Dham": "dʰˈaːm", "Dang": "ɖˈaːŋɡ", "bhajans": "bʰˈʌʤənz", "katha": "kˈʌtʰaː",
    "Prakriti": "pɾˈʌkɾɪtiː", "Prema": "pɾˈeːmə", "Hemanta": "ɦeːmˈʌntə", "Nashik": "nˈaːʃɪk", "Kalaram": "kaːlaːɾˈaːm", "Gufa": "ɡˈʊpʰaː", "Ramkund": "ɾaːmkˈʊɳɖ", "Simhastha": "sɪmɦˈʌstʰə", "Dakshina": "dˈʌkʂɪɳaː", "Atharva": "ətʰˈʌɾʋə", "Bhumi": "bʰˈuːmiː", "Devi": "dˈeːʋiː", "tulsi": "tˈʊlsiː", "chakravaka": "ʧəkɾəʋˈaːkə",
    "Shurpanakha": "ʃuːɾpəɳˈʌkʰaː", "Dushana": "dˈuːʂəɳə", "Janasthana": "ʤənəstʰˈaːnə", "Kumbhakarna": "kʊmbʰəkˈʌɾɳə", "Vibhishana": "ʋɪbʰˈiːʂəɳə", "Nasika": "nˈaːsɪkaː", "Ekapatni": "eːkəpˈʌtniː", "Purushottama": "pʊɾʊʂˈoːttəmə", "Saptapadi": "səptəpˈʌdiː", "Vrata": "ʋɾˈʌtə",
    "Sangharsha": "səŋɡʰˈʌɾʂə", "Kavacha": "kˈʌʋəʧə", "Kodanda": "koːdˈʌɳɖə", "Kodandarama": "koːdəɳɖəɾˈaːmə", "Ayudha": "aːjˈʊdʰə", "Navaratri": "nəʋəɾˈaːtɾiː", "Vijayadashami": "ʋɪʤəjəˈdʌʃəmiː",
    "Trishiras": "tɾɪʃˈɪɾaːs", "Atma": "ˈaːtmaː", "Vishvasa": "ʋɪʃʋˈaːsə", "Gada": "ɡˈʌdaː", "Devas": "dˈeːʋəz", "Ramachandra": "ɾaːməʧˈʌndɾə", "Kripalu": "kɾɪpˈaːluː", "Bhajman": "bʰˈʌʤmən", "Shri": "ʃɾˈiː",
    "Vivechana": "ʋɪʋˈeːʧənaː", "Dashanana": "dəʃˈaːnənə", "Hamsa": "ɦˈʌmsə", "Vahana": "ʋˈaːɦənə", "Lakshmi": "lˈʌkʃmiː",
    "Salaha": "səlˈaːɦ", "Mriga": "mɾˈɪɡə", "Vigraha": "ʋˈɪɡɾəɦə", "vigrahavan": "ʋˈɪɡɾəɦəʋaːn", "Hitaishi": "ɦɪtˈɛːʃiː", "Sulabhah": "sʊlˈʌbʰaːɦ", "purusha": "pˈʊɾʊʂaː", "rajan": "ɾˈaːʤən", "satatam": "sˈʌtətəm", "priyavadinah": "pɾɪjəʋˈaːdɪnəɦ", "apriyasya": "ˈʌpɾɪjəsjə", "pathyasya": "pˈʌtʰjəsjə", "vakta": "ʋˈʌktaː", "shrota": "ʃɾˈoːtaː", "durlabhah": "dˈʊɾləbʰəɦ", "Ramo": "ɾˈaːmoː", "dharmah": "dʰˈʌɾməɦ",
    "Swarna": "sʋˈʌɾɳə", "Maya": "mˈaːjaː", "Mrigatrishna": "mɾɪɡətˈɾɪʂɳaː", "Lila": "lˈiːlaː",
    "Sahasa": "sˈaːɦəsə", "Parivrajaka": "pəɾɪʋɾˈaːʤəkə", "Kamandalu": "kəmˈʌɳɖəluː", "Taittiriya": "tɛːttɪɾˈiːjə", "Upanishad": "ʊpˈʌnɪʂəd", "Mandodari": "məndˈoːdəɾiː", "Rekha": "ɾˈeːkʰaː", "Haran": "ɦˈʌɾəɳ",
    "Balidana": "bəlɪdˈaːnə", "Dhanush": "dʰˈʌnʊʂ", "Khadga": "kʰˈʌɖɡə", "Para": "pˈaːɾə", "Raja": "ɾˈaːʤaː",
    "Dhriti": "dʰˈɾɪtiː", "Ashoka": "əʃˈoːkə", "Vatika": "ʋˈaːʈɪkaː", "Trina": "tɾˈɪɳə", "rakshasis": "ɾˈaːkʃəsiːz", "Vaishakha": "ʋɛːʃˈaːkʰə", "Amman": "ˈʌmmən", "Nuwara": "nʊʋˈʌɾə", "Eliya": "ˈɛlɪjə",
    "Asha": "ˈaːʃaː", "Viraha": "ʋˈɪɾəɦə", "Kadamba": "kədˈʌmbə", "Nimitta": "nɪmˈɪttə", "Bilva": "bˈɪlʋə", "khaga": "kʰˈʌɡə", "madhukara": "mədʰʊkˈʌɾə", "shreni": "ʃɾˈeːɳiː", "tumha": "tˈʊmɦə", "dekhi": "dˈeːkʰiː", "mriganaini": "mɾɪɡənˈɛːniː", "Kalidasa": "kaːlɪdˈaːsə", "Meghaduta": "meːɡʰəˈduːtə", "Ramagiri": "ɾaːməɡˈɪɾiː", "Samarth": "səmˈʌɾtʰ", "Ramdas": "ɾaːmdˈaːs", "Jaya": "ʤˈʌjə",
    "Madhura": "mˈʌdʰʊɾə", "vak": "ʋˈaːk", "Vak": "ʋˈaːk", "Vali": "ʋˈaːliː", "Vayu": "ʋˈaːjuː", "Kishkindha": "kɪʂkˈɪndʰaː", "Bhikshu": "bʰˈɪkʂʊ", "Anjanadri": "ʌnʤənˈaːdɾiː", "Chalisa": "ʧaːlˈiːsaː", "vidyavan": "ʋɪdjaːʋˈaːn", "guni": "ɡˈʊɳiː", "ati": "ˈʌtiː", "chatur": "ʧˈaːtʊɾ",
    "Bhagavata": "bʰˈaːɡəʋətə", "Purana": "pʊɾˈaːɳə", "Ruma": "ɾˈuːmaː", "Sala": "sˈaːlə", "Malaya": "mˈʌləjə", "Sakhya": "sˈʌkʰjə", "Sudama": "sʊdˈaːmaː", "Chanakya": "ʧaːɳˈʌkjə", "Niti": "nˈiːtɪ",
    "Smriti": "smɾˈɪtiː", "Nupura": "nˈuːpʊɾə", "Keyura": "keːjˈuːɾə", "Kundala": "kˈʊɳɖələ", "Smaranam": "smˈʌɾəɳəm", "naham": "nˈaːɦəm", "janami": "ʤˈaːnaːmiː", "keyure": "keːjˈuːɾeː", "kundale": "kˈʊɳɖəleː", "nupure": "nˈuːpʊɾeː", "tv": "tʋ", "abhijanami": "əbʰɪʤˈaːnaːmiː", "nityam": "nˈɪtjəm", "padabhivandanat": "paːdaːbʰɪʋəndənˈaːt",
    "Mayavi": "maːjˈaːʋiː", "Maya": "mˈʌjə", "Asura": "ˈʌsʊɾə", "Ramarajya": "ɾaːməɾˈaːʤjə", "Tungabhadra": "tʊŋɡəbʰˈʌdɾaː",
    "Dundubhi": "dʊndʊbʰˈiː", "Tunira": "tuːɳˈiːɾə", "Eka": "ˈeːkə", "eka": "ˈeːkə", "bana": "bˈaːɳə", "patni": "pˈʌtniː", "Parvata": "pˈʌɾʋətə",
    "Prarthana": "pɾˈaːɾtʰənaː", "prarthana": "pɾˈaːɾtʰənaː", "Manu": "mˈʌnʊ", "Tara": "tˈaːɾaː", "Angada": "ˈʌŋɡədə", "Gajapushpi": "ɡəʤəpˈʊʂpiː", "Dvandva": "dʋˈʌndʋə", "yuddha": "jˈʊddʰə", "Raghukula": "ɾəɡʰʊkˈʊlə", "riti": "ɾˈiːtiː", "sada": "sˈʌdaː", "chali": "ʧˈʌliː", "prana": "pɾˈaːɳə", "jahun": "ʤˈaːɦũː", "baru": "bˈʌɾʊ", "bachanu": "bˈʌʧənʊ", "Awadhi": "ˈʌʋədʰiː",
}
# Lower case forms (dharma, seva, shraddha...) say the same as capitalised ones.
IPA.update({k.lower(): v for k, v in list(IPA.items()) if k.lower() not in IPA})

_WORD = re.compile(r"\b(" + "|".join(sorted(map(re.escape, IPA), key=len, reverse=True))
                   + r")(['’]s)?\b")


def to_phonemes(text, english):
    """Turn text into narrator sounds. `english(str)` phonemizes plain English."""
    out, pos = [], 0
    for m in _WORD.finditer(text):
        if text[pos:m.start()].strip():
            out.append(english(text[pos:m.start()]))
        out.append(IPA[m.group(1)] + ("z" if m.group(2) else ""))
        pos = m.end()
    if text[pos:].strip():
        out.append(english(text[pos:]))
    # Punctuation right after a name is kept by the English piece that follows.
    return re.sub(r"\s+([,.;:!?])", r"\1", " ".join(p.strip() for p in out if p.strip()))
