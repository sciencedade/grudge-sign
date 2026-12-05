import { CardDesign, PresetPack, RuleConfig, SignState, makeSlotId } from '../types/grudge';

export const DEFAULT_CONFIG: RuleConfig = {
  mode: 'MATRIX',
  restingPose: 'AMBUSH',
  triggerDistanceCm: 120,
  dwellMs: 1200,
  cooldownMs: 4000,
  lingerPenaltyMs: 7000,
  closeDelayMs: 3000,
  autoDeadThreshold: 10,
  autoDeadEnabled: true,
  muted: false,
  servoTrimDeg: 0,
  fullRefreshInterval: 6,
  tiers: [
    { minGrudgeCount: 0, temper: 'GENTLE', tone: 'CHIME' },
    { minGrudgeCount: 2, temper: 'BRISK', tone: 'BLIP' },
    { minGrudgeCount: 4, temper: 'SLAM', tone: 'WARN' },
    { minGrudgeCount: 7, temper: 'JITTER', tone: 'ALARM' },
  ],
};

type CardSeed = [string, string, string, string, boolean?];

function buildCards(
  table: Record<SignState, [CardSeed, CardSeed, CardSeed, CardSeed]>
): Record<string, CardDesign> {
  const out: Record<string, CardDesign> = {};
  (Object.keys(table) as SignState[]).forEach((state) => {
    table[state].forEach((seed, idx) => {
      const tier = idx as 0 | 1 | 2 | 3;
      const slot = makeSlotId(state, tier);
      const [title, subtitle, kaomoji, footerNote, invert] = seed;
      out[slot] = {
        slot,
        state,
        tier,
        title,
        subtitle,
        kaomoji,
        footerNote,
        titleSize: title.length <= 4 ? 36 : 26,
        subtitleSize: 13,
        border: tier >= 2 ? 'DOUBLE' : 'SOLID',
        invert: Boolean(invert ?? (state === 'DEAD' && tier >= 2)),
        showGrudgeBadge: true,
      };
    });
  });
  return out;
}

export const PRESET_PACKS: PresetPack[] = [
  {
    id: 'antisocial-classic',
    nameZh: '社恐默认套餐（可撸/在忙/别烦/已死）',
    nameEn: 'Anti-Social Classic',
    descZh: '从礼貌营业到彻底黑化的经典四态记仇门牌，适合工位与房门',
    descEn: 'Polite welcome escalating to deadpan hostility with every interruption',
    config: structuredClone(DEFAULT_CONFIG),
    cards: buildCards({
      PETTABLE: [
        ['可撸', '欢迎投喂 / 允许打断', '(｡･ω･｡)ﾉ', 'STATUS: OPEN FOR PATS'],
        ['勉强可撸', '有事快说，限两分钟', '(・_・;)', 'QUOTA RUNNING LOW'],
        ['限时可撸', '今天已经被打扰好几次了', '(¬_¬)', 'PAT WITH CAUTION'],
        ['别撸了！', '再摸一口直接咬人', '(╬ಠ益ಠ)', 'GRUDGE OVERFLOW IMMINENT', true],
      ],
      BUSY: [
        ['在忙', '正在专注，请留便条', '(￣ー￣)', 'DEEP WORK IN PROGRESS'],
        ['很忙！', '真的在忙，别站在门口看', '(；一_一)', 'STOP STARING AT ME'],
        ['忙疯了', '这个小本本已经记下你了', '(ノಠ益ಠ)ノ', 'RADAR LOGGED YOUR VISIT'],
        ['别逼我', '打断一次，工期延长两天', '┻━┻ ︵ヽ(`Д´)ﾉ', 'DO NOT TEST ME', true],
      ],
      DO_NOT_DISTURB: [
        ['别烦', '无事退朝，有事发消息', '(－_－) zzZ', 'ASYNC ONLY · NO KNOCK'],
        ['真别烦', '雷达已锁定你站了很久', '(ಠ_ಠ)', 'STEP AWAY FROM THE DOOR'],
        ['滚去发微信', '不要试图进行任何人类对话', '(╬ﾟДﾟ)', 'HUMANS NOT SUPPORTED'],
        ['别惹我！', '电量 1%，随时原地爆炸', '(╯°□°）╯︵ ┻━┻', 'HOSTILITY LEVEL: MAX', true],
      ],
      DEAD: [
        ['已死', '灵魂已离线，请明天再来', '(×_×)', 'NO SIGNS OF LIFE'],
        ['已死勿cue', '尸斑已出，勿扰勿念', '(x_x;)', 'DO NOT RESUSCITATE'],
        ['死透了', '敲门也没有用，已经火化', '†┏┛墓┗┓†', 'FLATLINE CONFIRMED', true],
        ['鬼都不见', '再靠近就顺着网线爬出来', '┏(｀ー´)┛', 'REST IN PEACE. SERIOUSLY.', true],
      ],
    }),
  },
  {
    id: 'dev-crunch',
    nameZh: '程序员保命套餐（上线/修Bug）',
    nameEn: 'Dev Crunch Survival',
    descZh: '专为敏捷冲刺、代码编译与线上救火打造的防需求打断神器',
    descEn: 'Anti-scope-creep shield for sprint deadlines and prod incidents',
    config: {
      ...structuredClone(DEFAULT_CONFIG),
      autoDeadThreshold: 8,
    },
    cards: buildCards({
      PETTABLE: [
        ['需求可谈', 'CI 全绿，欢迎友好探讨', '(ﾉ◕ヮ◕)ﾉ', 'BUILD: PASSING'],
        ['小需求行', '但先提 Issue 不要口头说', '(・_・)ゞ', 'NO TICKET NO TALK'],
        ['别加需求', '今天的咖啡因快耗尽了', '(；´Д｀)', 'SCOPE CREEP DETECTED'],
        ['真不能改', '再改需求直接回滚昨天', '(╬ಠ益ಠ)', 'FREEZE IN EFFECT', true],
      ],
      BUSY: [
        ['在修 Bug', '复现中，请勿呼吸太大声', '(-_-;)', 'DEBUGGING PROD'],
        ['编译中', '打断会丢失全部脑内堆栈', '(ノ_<。)', 'CONTEXT SWITCH = DEATH'],
        ['线上救火', '别问什么时候好，在看日志', '(ಠ益ಠ)', 'P0 INCIDENT ACTIVE'],
        ['别动鼠标', '谁碰键盘我就和谁急', '┻━┻ ︵ ヽ(°□°ヽ)', 'DANGER: LIVE HOTFIX', true],
      ],
      DO_NOT_DISTURB: [
        ['别烦我', '正在重构屎山，靠近者斩', '(ಠ_ಠ)', 'REFACTORING LEGACY'],
        ['退后半米', '产品经理靠近自动报警', '(╬◣д◢)', 'PM PROXIMITY ALERT'],
        ['勿发新包', '周五下午严禁任何发布', '(╯°Д°)╯︵ /(.□ . \\)', 'NO FRIDAY DEPLOY'],
        ['已开防爆', '一切问题请找昨天的自己', '凸(｀0´)凸', 'WONTFIX · BY DESIGN', true],
      ],
      DEAD: [
        ['已删库', '开玩笑的，但我确实睡着了', '(X_X)', 'KERNEL PANIC'],
        ['CPU 过热', '大脑已降频至 0.1 GHz', '(×_×)', 'OUT OF MEMORY'],
        ['灵魂跑路', '工位上只剩一具温热躯壳', '† 404 †', 'PROCESS TERMINATED', true],
        ['已升天', '有事烧香，勿提需求', '╰(°▽°)╯†', 'R.I.P. DEVELOPER', true],
      ],
    }),
  },
  {
    id: 'cat-boss',
    nameZh: '猫主子营业套餐（吸猫需预约）',
    nameEn: 'Cat Boss Edition',
    descZh: '猫咖老板/养猫人/高冷灵魂专用：从准许吸猫到哈气劝退',
    descEn: 'From royal petting permission to full hiss warning',
    config: structuredClone(DEFAULT_CONFIG),
    cards: buildCards({
      PETTABLE: [
        ['准许吸猫', '今日心情不错，可摸两下', '(=^･ω･^=)', 'PURR MODE: ON'],
        ['仅限下巴', '超时未给小鱼干将翻脸', '(=①ω①=)', 'TREATS REQUIRED'],
        ['营业将尽', '尾巴已经开始不耐烦甩动', '(=｀ω´=)', 'TAIL SWISH WARNING'],
        ['不给吸了', '再伸手就给你一记猫猫拳', '(=ↀωↀ=)✧', 'CLAWS DEPLOYED', true],
      ],
      BUSY: [
        ['正在舔毛', '本喵忙着理毛，退下吧', '(=^-ω-^=)', 'GROOMING SESSION'],
        ['盯鸽子中', '窗外有大鸟，勿挡本喵视线', '(=ﾟωﾟ)ﾉ', 'TARGET ACQUIRED'],
        ['踩奶加班', '很严肃的工作，别打岔', '(=ＴェＴ=)', 'KNEADING OVERTIME'],
        ['别挡 Wi-Fi', '本喵正忙着把水杯推下桌', '(=｀ェ´=)', 'GRAVITY TEST ACTIVE', true],
      ],
      DO_NOT_DISTURB: [
        ['本喵烦了', '两脚兽请保持一米安全距', '(=；ェ；=)', 'NO TOUCHY'],
        ['哈气警告', '你已经触发了二次雷达警报', '(=｀Д´=)', 'HISSING IMMINENT'],
        ['飞机耳了', '最后一次警告：快去开罐头', '(=°Д°=)', 'EARS FLAT · BACK OFF'],
        ['抓沙发去', '这笔账记在猫抓板上了', 'ヾ(=｀⌒´=)ノ', 'FURNITURE AT RISK', true],
      ],
      DEAD: [
        ['已成猫饼', '融化在阳光里，请勿打扰', '(=_=)zzZ', 'LIQUID CAT STATE'],
        ['本喵已死', '除非开罐头否则不会复活', '(×ω×)', 'ONLY TUNA REVIVES'],
        ['勿cue本喵', '翻肚皮是陷阱，别上当', '†(=✖_✖=)†', 'TRAP ARMED', true],
        ['已飞升喵星', '人类真烦，明天再宠幸你', '✧(=✪ ᆺ ✪=)✧', 'LEFT THE PLANET', true],
      ],
    }),
  },
  {
    id: 'finals-dorm',
    nameZh: '宿舍考试周套餐（别问复习进度）',
    nameEn: 'Finals Week Dorm',
    descZh: '宿舍房门/书桌救星：防室友闲聊、防问考得怎么样',
    descEn: 'Dorm door guard against small talk during exam crunch',
    config: {
      ...structuredClone(DEFAULT_CONFIG),
      triggerDistanceCm: 100,
    },
    cards: buildCards({
      PETTABLE: [
        ['可带饭', '奶茶半糖去冰，谢谢义父', '(★^O^★)', 'SNACKS WELCOME'],
        ['仅限送水', '不要问我高数复习到第几章', '(´･_･`)', 'NO EXAM QUESTIONS'],
        ['别聊八卦', '我真的只剩三小时预习了', '(;´༎ຶД༎ຶ`)', 'SPEEDRUNNING TEXTBOOK'],
        ['别进门！', '现在进来只能帮我背重点', '(╬ﾟдﾟ)', 'STUDY PANIC MODE', true],
      ],
      BUSY: [
        ['极限预习', '女娲补天中，勿扰', '(ง •̀_•́)ง', 'CRAMMING CHAPTER 1-12'],
        ['背书失智', '问就是没背完，勿念', '(◎_◎;)', 'MEMORY BUFFER FULL'],
        ['默写公式', '打断一下整页公式全忘光', '(╯°□°)╯', 'DO NOT INTERRUPT'],
        ['别叫我！', '已经开始用咖啡当水喝了', '(ಠ益ಠ)', 'CAFFEINE TOXICITY', true],
      ],
      DO_NOT_DISTURB: [
        ['别烦考生', '再问进度直接表演当场落泪', '(T_T)', 'FRAGILE EMOTIONAL STATE'],
        ['退退退！', '学霸请绕道，学渣在渡劫', '(╬ಠ_ಠ)', 'DO NOT FLEX'],
        ['禁止外放', '请戴上耳机拯救室友生命', '(メ｀ロ´)', 'QUIET ZONE'],
        ['杀意已决', '谁敢现在推门谁请全寝夜宵', '(╯°Д°)╯︵ ┻━┻', 'TRESPASSERS PAY DINNER', true],
      ],
      DEAD: [
        ['复习已死', '重修明年再战，请勿瞻仰', '(×_×)', 'SEE YOU NEXT SEMESTER'],
        ['考前入土', '目前心态非常安详（假的）', '†┏┛学┗┓†', 'BRAIN NOT FOUND'],
        ['灵魂出窍', '不要试图唤醒这具躯壳', '(x_x)', 'SLEEP DEBT: 48H', true],
        ['勿烧高数', '只求低空飞过，阿门', '(-人-)', 'PRAY FOR 60 PTS', true],
      ],
    }),
  },
  {
    id: 'wfh-onair',
    nameZh: '远程居家办公套餐（开麦勿入）',
    nameEn: 'WFH On-Air Studio',
    descZh: '书房门外防家人/快递/室友闯镜：开会中自动拉响警报',
    descEn: 'Home office door guard for live calls and recording sessions',
    config: structuredClone(DEFAULT_CONFIG),
    cards: buildCards({
      PETTABLE: [
        ['未开麦', '可以进门，允许投递水果', '(^_^)b', 'MIC MUTED · SAFE'],
        ['准备开会', '五分钟后开会，有事长话短说', '(・_・)', 'MEETING IN 5 MIN'],
        ['别进镜头', '摄像头已开启但暂时静音', '(°_°;)', 'CAMERA ON'],
        ['快出去！', '随时可能点名发言，别出声', '(◎_◎;)', 'DO NOT ENTER FRAME', true],
      ],
      BUSY: [
        ['正在开会', '视频会议中，请勿推门', '[ ON AIR ]', 'LIVE VIDEO CALL'],
        ['正在录音', '麦克风很灵敏，请轻手轻脚', '((MIC LIVE))', 'HIGH GAIN MIC'],
        ['汇报中！', '老板正在屏幕对面看着门口', '(；☉_☉)', 'EXEC ON CALL'],
        ['嘘！！', '不要在门口问中午吃什么！', '(╬ﾟдﾟ)', 'SILENCE PLEASE', true],
      ],
      DO_NOT_DISTURB: [
        ['勿入书房', '所有快递请放门垫上谢谢', '[ DO NOT ENTER ]', 'CALL IN PROGRESS'],
        ['说了开会', '再敲门全场参会人员都听见了', '(ಠ_ಠ)', 'AUDIO LEAK ALERT'],
        ['别喊我名', '正在共享屏幕，千万别弹窗', '(ﾉД`)', 'SCREEN SHARING LIVE'],
        ['求求了！', '让我安安静静撑完这个会吧', '(/ω＼)', 'MEETING SURVIVAL', true],
      ],
      DEAD: [
        ['会开完了', '但人已经被废话吸干了', '(×_×)', 'MEETING FATIGUE'],
        ['已下线', '这可能是个本该发邮件的会', '(-_-)', 'COULD BE AN EMAIL'],
        ['今日闭麦', '不再接收任何人类语音输入', '† OFF AIR †', 'VOICE QUOTA ZERO', true],
        ['已关机', '明天九点前请勿唤醒', '(x_x) zzZ', 'OUT OF OFFICE', true],
      ],
    }),
  },
];
