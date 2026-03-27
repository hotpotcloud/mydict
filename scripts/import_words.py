#!/usr/bin/env python3
"""快速导入核心词库到 SQLite"""
import sqlite3, os

# 找到开发环境数据库
DB_PATHS = [
    os.path.join(os.environ.get('APPDATA', ''), 'com.dict.app', 'dict.db'),
    os.path.join(os.environ.get('LOCALAPPDATA', ''), 'com.dict.app', 'dict.db'),
]

DB = None
for p in DB_PATHS:
    if os.path.exists(p):
        DB = p
        break

if not DB:
    DB = os.path.join(os.environ.get('APPDATA', ''), 'com.dict.app', 'dict.db')
    os.makedirs(os.path.dirname(DB), exist_ok=True)

print(f"数据库路径: {DB}")

conn = sqlite3.connect(DB)
cur = conn.cursor()

# 建表
cur.execute("""
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    color TEXT,
    is_builtin INTEGER DEFAULT 0
)
""")
for name, color in [('CET4','#4CAF50'),('CET6','#2196F3'),('雅思','#FF9800'),('托福','#9C27B0'),('GRE','#F44336')]:
    cur.execute("INSERT OR IGNORE INTO categories (name,color,is_builtin) VALUES (?,?,1)", (name,color))

cur.execute("""
CREATE TABLE IF NOT EXISTS words (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL COLLATE NOCASE UNIQUE,
    phonetic_us TEXT,
    phonetic_uk TEXT,
    definition TEXT NOT NULL,
    examples TEXT,
    collocations TEXT,
    etymology TEXT,
    difficulty INTEGER DEFAULT 3,
    frequency INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_word ON words(word)")

cur.execute("""
CREATE TABLE IF NOT EXISTS word_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    FOREIGN KEY (word_id) REFERENCES words(id),
    FOREIGN KEY (category_id) REFERENCES categories(id),
    UNIQUE(word_id,category_id)
)
""")

# 核心词库
# (单词, 美式音标, 英式音标, 中文释义, 例句, 搭配, 词源, 难度, 分类)
WORDS = [
 ("able","/ˈeɪbl/","/ˈeɪbl/","adj. 能够的；有能力的","He is able to speak three languages.","be able to, able to do something","源自拉丁语habilis",1,"CET4"),
 ("about","/əˈbaʊt/","/əˈbaʊt/","adv. 大约；关于","What is the book about?","about to, be about to, think about","源自古英语onbutan",1,"CET4"),
 ("above","/əˈbʌv/","/əˈbʌv/","adv. 在上面","The birds are flying above the clouds.","above all, above mentioned","源自古英语abufan",1,"CET4"),
 ("abroad","/əˈbrɔːd/","/əˈbrɔːd/","adv. 到国外；在海外","She went abroad to study medicine.","go abroad, from abroad","源自古英语on+breost",1,"CET4"),
 ("absolute","/ˈæbsəluːt/","/ˈæbsəluːt/","adj. 绝对的；完全的","That is absolute nonsense!","absolute power, absolute truth","源自拉丁语absolutus",2,"CET4"),
 ("absorb","/əbˈzɔːrb/","/əbˈzɔːb/","v. 吸收；吸引","Plants absorb water from the soil.","absorb into, be absorbed in","源自拉丁语absorbere",2,"CET4"),
 ("abstract","/ˈæbstrækt/","/ˈæbstrækt/","adj. 抽象的；n. 摘要","The concept of beauty is abstract.","abstract art, abstract noun","源自拉丁语abstractus",2,"CET4"),
 ("abundant","/əˈbʌndənt/","/əˈbʌndənt/","adj. 丰富的；大量的","China has abundant natural resources.","abundant in, abundant supply","源自拉丁语abundans",2,"CET4"),
 ("academic","/ˌækəˈdemɪk/","/ˌækəˈdemɪk/","adj. 学术的；大学的","She has excellent academic achievements.","academic year, academic research","源自Academy（柏拉图学园）",2,"CET4"),
 ("accent","/ˈæksent/","/ˈæksənt/","n. 口音；重音","He speaks English with a French accent.","speak with an accent","源自拉丁语accentus",1,"CET4"),
 ("accept","/əkˈsept/","/əkˈsept/","v. 接受；承认","Please accept my sincere apologies.","accept an invitation, accept responsibility","源自拉丁语acceptare",1,"CET4"),
 ("access","/ˈækses/","/ˈækses/","n. 进入；访问；v. 访问","Students have access to the library 24/7.","access to, gain access, open access","源自拉丁语accessus",2,"CET4"),
 ("accident","/ˈæksɪdənt/","/ˈæksɪdənt/","n. 事故；意外","There was a car accident on the highway.","by accident, traffic accident","源自拉丁语accidens",1,"CET4"),
 ("accomplish","/əˈkʌmplɪʃ/","/əˈkʌmplɪʃ/","v. 完成；达到","We accomplished our mission successfully.","accomplish a goal, accomplish a task","源自古法语accomplir",2,"CET4"),
 ("account","/əˈkaʊnt/","/əˈkaʊnt/","n. 账户；描述","She opened a bank account yesterday.","account for, on account of","源自古法语acont",2,"CET4"),
 ("accurate","/ˈækjərət/","/ˈækjʊrət/","adj. 准确的；精确的","The weather forecast is usually accurate.","accurate information, accurate data","源自拉丁语accuratus",2,"CET4"),
 ("achieve","/əˈtʃiːv/","/əˈtʃiːv/","v. 实现；达到","She worked hard to achieve her goals.","achieve success, achieve a result","源自古法语achever",1,"CET4"),
 ("acknowledge","/əkˈnɒlɪdʒ/","/əkˈnɑːlɪdʒ/","v. 承认；确认","He acknowledged his mistake.","acknowledge receipt, acknowledge defeat","源自古英语acnawan",2,"CET4"),
 ("acquire","/əˈkwaɪər/","/əˈkwaɪər/","v. 获得；收购","She acquired a taste for classical music.","acquire knowledge, acquire a company","源自拉丁语acquirere",2,"CET4"),
 ("across","/əˈkrɒs/","/əˈkrɔːs/","adv. 横过；穿过","The river is 500 meters across.","come across, across from, go across","源自古英语an+cros",1,"CET4"),
 ("active","/ˈæktɪv/","/ˈæktɪv/","adj. 积极的；活跃的","He leads an active lifestyle.","active participant, take an active role","源自拉丁语activus",1,"CET4"),
 ("activity","/ækˈtɪvəti/","/ækˈtɪvəti/","n. 活动","Outdoor activities are good for health.","physical activity, social activity","源自拉丁语activitas",1,"CET4"),
 ("actual","/ˈæktʃuəl/","/ˈæktʃuəl/","adj. 实际的；真实的","What is the actual situation?","actual cost, actual performance","源自拉丁语actualis",1,"CET4"),
 ("adapt","/əˈdæpt/","/əˈdæpt/","v. 适应；改编","The movie was adapted from a novel.","adapt to, adapt from, adapt for","源自拉丁语adaptare",2,"CET4"),
 ("add","/æd/","/æd/","v. 添加；增加","Please add some sugar to the tea.","add up, add to, add something in","源自拉丁语addere",1,"CET4"),
 ("address","/əˈdres/","/əˈdres/","n. 地址；v. 处理","What is your email address?","email address, home address, address an issue","源自古法语adresser",1,"CET4"),
 ("adequate","/ˈædɪkwət/","/ˈædɪkwət/","adj. 足够的；适当的","The food was adequate but not excellent.","adequate for, adequate to","源自拉丁语adaequatus",2,"CET4"),
 ("adjust","/əˈdʒʌst/","/əˈdʒʌst/","v. 调整；适应","You need to adjust your schedule.","adjust to, adjust something","源自古法语ajuster",2,"CET4"),
 ("admire","/ədˈmaɪər/","/ədˈmaɪə/","v. 钦佩；欣赏","I really admire your courage.","admire for, admire greatly","源自拉丁语admirari",1,"CET4"),
 ("admit","/ədˈmɪt/","/ədˈmɪt/","v. 承认；准许进入","He admitted that he was wrong.","admit to, admit doing something","源自拉丁语admittere",1,"CET4"),
 ("adopt","/əˈdɒpt/","/əˈdɑːpt/","v. 收养；采用","They decided to adopt a child.","adopt a policy, adopt a child","源自拉丁语adoptare",2,"CET4"),
 ("adult","/əˈdʌlt/","/əˈdʌlt/","n. 成年人；adj. 成年的","This movie is for adults only.","adult education, young adult","源自拉丁语adultus",1,"CET4"),
 ("advance","/ədˈvæns/","/ədˈvæns/","v. 前进；推进","The troops advanced toward the city.","in advance, advance in, advance technology","源自古法语avancer",2,"CET4"),
 ("advantage","/ədˈvæntɪdʒ/","/ədˈvæntɪdʒ/","n. 优势；好处","There are many advantages to living in a big city.","take advantage of, have an advantage","源自古法语avantage",1,"CET4"),
 ("adventure","/ədˈventʃər/","/ədˈventʃər/","n. 冒险；奇遇","Their trip to Africa was a great adventure.","sense of adventure, adventure travel","源自古法语aventure",1,"CET4"),
 ("advertise","/ˈædvərtaɪz/","/ˈædvərtaɪz/","v. 做广告；宣传","They advertised their products on TV.","advertise for, advertise a job","源自拉丁语advertiseo",2,"CET4"),
 ("advice","/ədˈvaɪs/","/ədˈvaɪs/","n. 建议；劝告","Can you give me some advice?","take advice, follow advice, a piece of advice","源自古法语avis",1,"CET4"),
 ("advise","/ədˈvaɪz/","/ədˈvaɪz/","v. 建议；劝告","I would advise you to wait.","advise doing, advise someone to","源自古法语aviser",1,"CET4"),
 ("affect","/əˈfekt/","/əˈfekt/","v. 影响；感染","The weather will affect our plans.","affect greatly, affect slightly","源自拉丁语afficere",2,"CET4"),
 ("afford","/əˈfɔːrd/","/əˈfɔːd/","v. 负担得起","I cannot afford a new car.","afford to do something, can afford","源自古英语geforthian",1,"CET4"),
 ("afraid","/əˈfreɪd/","/əˈfreɪd/","adj. 害怕的；担心的","Don't be afraid of making mistakes.","be afraid to, be afraid of","源自古英语afred",1,"CET4"),
 ("after","/ˈæftər/","/ˈɑːftə/","adv. 在...之后","Let's meet after work.","after all, look after, run after","源自古英语aefter",1,"CET4"),
 ("again","/əˈɡen/","/əˈɡen/","adv. 再；又一次","Please try again.","again and again, once again","源自古英语ongean",1,"CET4"),
 ("against","/əˈɡenst/","/əˈɡenst/","prep. 反对；靠着","She leaned against the wall.","against the law, against all odds","源自古英语ongagn",1,"CET4"),
 ("age","/eɪdʒ/","/eɪdʒ/","n. 年龄；时代","What is your age?","at the age of, for ages","源自古英语eald",1,"CET4"),
 ("agency","/ˈeɪdʒənsi/","/ˈeɪdʒənsi/","n. 代理；机构","She works for a travel agency.","government agency, news agency","源自拉丁语agentia",2,"CET4"),
 ("agent","/ˈeɪdʒənt/","/ˈeɪdʒənt/","n. 代理人；特工","He is a secret agent.","travel agent, insurance agent","源自拉丁语agens",2,"CET4"),
 ("agree","/əˈɡriː/","/əˈɡriː/","v. 同意；赞成","I agree with your opinion.","agree to, agree on, agree with","源自古法语agreer",1,"CET4"),
 ("agreement","/əˈɡriːmənt/","/əˈɡriːmənt/","n. 协议；一致","They signed an agreement yesterday.","reach an agreement, in agreement","源自古法语agreement",2,"CET4"),
 ("ahead","/əˈhed/","/əˈhed/","adv. 在前面；向前","Go straight ahead.","ahead of, go ahead","源自古英语onhead",1,"CET4"),
 ("aid","/eɪd/","/eɪd/","n./v. 帮助；援助","They provided first aid to the victim.","first aid, aid in, come to someone's aid","源自拉丁语adjutare",1,"CET4"),
 ("aim","/eɪm/","/eɪm/","v. 瞄准；n. 目标","He aimed the gun at the target.","aim at, take aim, aim to do","源自古法语aesmer",1,"CET4"),
 ("air","/er/","/eə/","n. 空气；天空","Let's go out for some fresh air.","by air, in the air, on the air","源自拉丁语aer",1,"CET4"),
 ("aircraft","/ˈerkræft/","/ˈeəkrɑːft/","n. 飞机；航空器","The aircraft took off on time.","aircraft carrier, passenger aircraft","源自air+craft",2,"CET4"),
 ("airline","/ˈerlaɪn/","/ˈeəlaɪn/","n. 航空公司","Which airline are you flying with?","international airline, airline ticket","源自air+line",1,"CET4"),
 ("airport","/ˈerpɔːrt/","/ˈeəpɔːt/","n. 机场","I'll pick you up at the airport.","airport terminal, international airport","源自air+port",1,"CET4"),
 ("alarm","/əˈlɑːrm/","/əˈlɑːm/","n. 警报；闹钟","The alarm went off at 6 AM.","fire alarm, alarm clock, false alarm","源自古意大利语allarme",2,"CET4"),
 ("album","/ˈælbəm/","/ˈælbəm/","n. 相册；专辑","This is a photo album of our family.","photo album, music album, debut album","源自拉丁语album",1,"CET4"),
 ("alcohol","/ˈælkəhɒl/","/ˈælkəhɒl/","n. 酒精；酒","The drink contains no alcohol.","alcohol abuse, alcohol consumption","源自阿拉伯语al-kuhl",2,"CET4"),
 ("alike","/əˈlaɪk/","/əˈlaɪk/","adj./adv. 相像的（地）","The two sisters look very much alike.","look alike, be alike, alike to","源自古英语gelic",2,"CET4"),
 ("alive","/əˈlaɪv/","/əˈlaɪv/","adj. 活着的；活泼的","Is she still alive?","be alive, alive and well, come alive","源自古英语on+life",1,"CET4"),
 ("allow","/əˈlaʊ/","/əˈlaʊ/","v. 允许","Smoking is not allowed here.","allow to, allow for, allow someone to","源自古法语aloer",1,"CET4"),
 ("almost","/ˈɔːlmoʊst/","/ˈɔːlməʊst/","adv. 几乎；差不多","It's almost time to go.","almost never, almost everything","源自古英语ealmest",1,"CET4"),
 ("alone","/əˈloʊn/","/əˈləʊn/","adj./adv. 单独的（地）","She lives alone in a small apartment.","leave alone, let alone, stand alone","源自古英语allane",1,"CET4"),
 ("along","/əˈlɔːŋ/","/əˈlɒŋ/","prep./adv. 沿着","Walk along this street.","along with, get along, come along","源自古英语andlang",1,"CET4"),
 ("aloud","/əˈlaʊd/","/əˈlaʊd/","adv. 大声地；出声地","Please read the text aloud.","read aloud, think aloud","源自古英语of+lud",1,"CET4"),
 ("already","/ɔːlˈredi/","/ɔːlˈredi/","adv. 已经","I've already finished my homework.","already done, not already","源自古英语eall+redy",1,"CET4"),
 ("also","/ˈɔːlsoʊ/","/ˈɔːlsəʊ/","adv. 也；同样","She also likes playing tennis.","not only... but also, also ran","源自古英语ealswa",1,"CET4"),
 ("alter","/ˈɔːltər/","/ˈɔːltə/","v. 改变；修改","You can alter your plans if needed.","alter something, alter into","源自拉丁语alterare",2,"CET4"),
 ("although","/ɔːlˈðoʊ/","/ɔːlˈðəʊ/","conj. 虽然；尽管","Although it was raining, we went out.","although... yet, even although","源自古英语ealthah",2,"CET4"),
 ("always","/ˈɔːlweɪz/","/ˈɔːlweɪz/","adv. 总是；永远","She is always smiling.","always and forever, almost always","源自古英语ealne+weg",1,"CET4"),
 ("amaze","/əˈmeɪz/","/əˈmeɪz/","v. 使惊奇；使惊讶","Her talent never ceases to amaze me.","amaze by, amaze at, be amazed","源自希腊语amazein",2,"CET4"),
 ("ambition","/æmˈbɪʃn/","/æmˈbɪʃən/","n. 雄心；抱负","He has great ambitions for the future.","ambition for, political ambition","源自拉丁语ambitio",2,"CET4"),
 ("ambulance","/ˈæmbjələns/","/ˈæmbjʊləns/","n. 救护车","Call an ambulance immediately!","ambulance service, ambulance driver","源自拉丁语ambulare",1,"CET4"),
 ("among","/əˈmʌŋ/","/əˈmʌŋ/","prep. 在...之中","She is popular among her colleagues.","among others, among us, one among","源自古英语onmang",1,"CET4"),
 ("amount","/əˈmaʊnt/","/əˈmaʊnt/","n. 数量；总额","A large amount of money was stolen.","amount to, in amount, total amount","源自古法语amounter",2,"CET4"),
 ("amuse","/əˈmjuːz/","/əˈmjuːz/","v. 使愉快；逗笑","The clown amused the children.","amuse oneself, be amused at","源自法语amuser",2,"CET4"),
 ("analyze","/ˈænəlaɪz/","/ˈænəlaɪz/","v. 分析","Let's analyze the data carefully.","analyze thoroughly, analyze into","源自希腊语analysis",2,"CET4"),
 ("ancient","/ˈeɪnʃənt/","/ˈeɪnʃənt/","adj. 古代的；古老的","This is an ancient temple.","ancient history, ancient civilization","源自拉丁语antiquus",1,"CET4"),
 ("anger","/ˈæŋɡər/","/ˈæŋɡə/","n. 愤怒；v. 使发怒","He could hardly contain his anger.","in anger, fly into a rage, with anger","源自古英语eangr",2,"CET4"),
 ("angle","/ˈæŋɡl/","/ˈæŋɡl/","n. 角；角度","Measure the angle with a protractor.","right angle, at an angle, from all angles","源自拉丁语angulus",2,"CET4"),
 ("angry","/ˈæŋɡri/","/ˈæŋɡri/","adj. 生气的；愤怒的","She was angry with him for being late.","angry at, angry with, get angry","源自anger+y",1,"CET4"),
 ("animal","/ˈænɪml/","/ˈænɪməl/","n. 动物；adj. 动物的","A dog is a domestic animal.","wild animal, farm animal, animal kingdom","源自拉丁语animalis",1,"CET4"),
 ("announce","/əˈnaʊns/","/əˈnaʊns/","v. 宣布；通知","The government announced a new policy.","announce publicly, announce to","源自拉丁语annuntiare",2,"CET4"),
 ("annoy","/əˈnɔɪ/","/əˈnɔɪ/","v. 使烦恼；打扰","The noise really annoys me.","be annoyed with, get annoyed","源自古法语anoier",2,"CET4"),
 ("annual","/ˈænjuəl/","/ˈænjuəl/","adj. 年度的；一年一次的","This is our annual meeting.","annual report, annual income, annual event","源自拉丁语annuus",2,"CET4"),
 ("another","/əˈnʌðər/","/əˈnʌðə/","adj. 另一个的","I need another cup of coffee.","one another, another one","源自古英语an+other",1,"CET4"),
 ("answer","/ˈænsər/","/ˈɑːnsə/","n./v. 回答；答复","Please answer the question.","answer the phone, answer to someone","源自古英语andswaru",1,"CET4"),
 ("anticipate","/ænˈtɪsɪpeɪt/","/ænˈtɪsɪpeɪt/","v. 预料；预期","We anticipate strong growth this year.","anticipate problems, anticipate doing","源自拉丁语anticipare",2,"CET4"),
]

# 获取分类 ID 缓存
cat_cache = {}
def get_cat_id(name):
    if name not in cat_cache:
        r = cur.execute("SELECT id FROM categories WHERE name = ?", (name,)).fetchone()
        cat_cache[name] = r[0] if r else None
    return cat_cache[name]

# 导入
inserted = 0
skipped = 0
for w in WORDS:
    word, ph_us, ph_uk, defn, ex, coll, ety, diff, cat_name = w
    try:
        cur.execute("INSERT OR IGNORE INTO words (word, phonetic_us, phonetic_uk, definition, examples, collocations, etymology, difficulty) VALUES (?,?,?,?,?,?,?,?)",
                    (word, ph_us, ph_uk, defn, ex, coll, ety, diff))
        if cur.rowcount > 0:
            inserted += 1
            cat_id = get_cat_id(cat_name)
            if cat_id:
                word_id = cur.execute("SELECT id FROM words WHERE word = ?", (word,)).fetchone()[0]
                cur.execute("INSERT OR IGNORE INTO word_categories (word_id, category_id) VALUES (?,?)", (word_id, cat_id))
        else:
            skipped += 1
    except Exception as e:
        print(f"  Warning: {word}: {e}")

conn.commit()
total = cur.execute("SELECT COUNT(*) FROM words").fetchone()[0]
print(f"\nDone! Inserted {inserted}, Skipped {skipped} (existed)")
print(f"Total words: {total}")
conn.close()