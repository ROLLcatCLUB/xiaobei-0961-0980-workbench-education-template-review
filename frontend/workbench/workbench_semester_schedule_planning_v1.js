(function () {
  "use strict";

  const BASIC_INFO_KEY = "xiaobei_semester_basic_info_inputs_v1";
  const ACTIVE_QUESTION_KEY = "xiaobei_semester_active_question_v1";
  const DEMO_STAGE_KEY = "xiaobei_semester_demo_stage_v1";

  function readStoredInputs() {
    try {
      const raw = window.localStorage && window.localStorage.getItem(BASIC_INFO_KEY);
      const parsed = raw ? JSON.parse(raw) : {};
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (_) {
      return {};
    }
  }

  function writeStoredInputs(values) {
    try {
      if (window.localStorage) window.localStorage.setItem(BASIC_INFO_KEY, JSON.stringify(values || {}));
    } catch (_) {}
  }

  const teacherInputs = readStoredInputs();

  function readActiveQuestionKey() {
    try {
      return window.sessionStorage ? String(window.sessionStorage.getItem(ACTIVE_QUESTION_KEY) || "") : "";
    } catch (_) {
      return "";
    }
  }

  function writeActiveQuestionKey(key) {
    try {
      if (!window.sessionStorage) return;
      if (key) window.sessionStorage.setItem(ACTIVE_QUESTION_KEY, key);
      else window.sessionStorage.removeItem(ACTIVE_QUESTION_KEY);
    } catch (_) {}
  }

  let activeQuestionKey = readActiveQuestionKey();
  let demoStage = readDemoStage();

  function readDemoStage() {
    try {
      return window.sessionStorage ? String(window.sessionStorage.getItem(DEMO_STAGE_KEY) || "input") : "input";
    } catch (_) {
      return "input";
    }
  }

  function writeDemoStage(stage) {
    demoStage = stage || "input";
    try {
      if (window.sessionStorage) window.sessionStorage.setItem(DEMO_STAGE_KEY, demoStage);
    } catch (_) {}
    return demoStage;
  }

  const basicFields = [
    {
      key: "semester",
      label: "学期",
      placeholder: "如 2025-2026 学年第一学期 / 第二学期",
      note: "第一学期一般从 9 月 1 日前后开始，到第二年 1 月或 2 月结束；第二学期通常从 1-3 月某一天开学，到 6 月 30 日前结束。小备需要查看校历和周末安排，判断第一周、寒假、期末最后 1-2 周是否排新课。"
    },
    {
      key: "gradeSubject",
      label: "年级学科",
      placeholder: "例如 四年级美术",
      note: "年级会影响学情判断、教材目录读取、单元难度和每课时任务容量，需要老师先确认。"
    },
    {
      key: "weeklyLessons",
      label: "每周课时",
      placeholder: "例如 每周 1 节 / 每周 2 节",
      note: "每周课时决定总课时容量。小备会结合校历周次、假期、活动周和教材目录，先估算每个单元可安排几课时，再请老师确认。"
    },
    {
      key: "activityWeeks",
      label: "活动周",
      placeholder: "如创艺节、考试周、运动会、期末展示周",
      note: "活动周、考试周和期末整理周可能不排新课，需要提前标记，避免把核心单元压到不可教学周。"
    },
    {
      key: "textbookCatalog",
      label: "教材目录",
      inputType: "file",
      placeholder: "可选：上传教材目录",
      emptyText: "可选，后续可关联知识库",
      required: false,
      note: "教材目录是单元课时分配的主要依据。当前先由老师上传或粘贴，后续再接入知识库中的教材结构。"
    }
  ];

  function filledValue(key) {
    return String(teacherInputs[key] || "").trim();
  }

  function allBasicInfoFilled() {
    return basicFields.filter(item => item.required !== false).every(item => filledValue(item.key));
  }

  function fieldByKey(key) {
    return basicFields.find(item => item.key === key) || null;
  }

  function firstMissingField() {
    return basicFields.find(item => item.required !== false && !filledValue(item.key)) || null;
  }

  function nextFieldAfter(key) {
    const index = basicFields.findIndex(item => item.key === key);
    if (index < 0) return firstMissingField();
    return basicFields.slice(index + 1).find(item => item.required !== false && !filledValue(item.key)) || firstMissingField();
  }

  function setActiveQuestion(key) {
    activeQuestionKey = key || "";
    writeActiveQuestionKey(activeQuestionKey);
    return activeQuestionKey;
  }

  function questionForField(field) {
    if (!field) return "";
    const questions = {
      semester: "先确认学期：这是哪个学年、第一学期还是第二学期？可以直接说：2025-2026学年第一学期。",
      gradeSubject: "接着确认年级学科：这份课务安排面向哪个年级和什么学科？例如：四年级美术。",
      weeklyLessons: "再确认每周课时：这个班每周上几节美术？例如：每周1节，或单双周不同。",
      activityWeeks: "还要标出活动周：这个学期有哪些不排新课或需要预留的周？例如运动会、创艺节、考试周、期末展示周；如果没有，也可以直接说“暂无活动周”。",
      textbookCatalog: "教材目录可以先不上传。后续可以从知识库关联教材目录，也可以在右侧手动上传。"
    };
    return questions[field.key] || field.placeholder || `请补充${field.label}。`;
  }

  function replyForQuestion(field, heading) {
    if (!field) return readyReply();
    setActiveQuestion(field.key);
    const current = filledValue(field.key);
    const currentLine = current
      ? `右侧当前显示：${field.inputType === "file" ? `已上传 ${current}` : current}。如果沿用，直接回复“沿用”；如果不对，就直接发新的内容。`
      : "";
    return [
      `### ${heading || "我先追问一个基础信息"}`,
      "",
      "我会在左侧和你一项一项确认，右侧只是同步工作区；信息没收齐前，我不直接生成通用草稿。",
      "",
      "---",
      "",
      `**需要老师确认：${field.label}**`,
      "",
      currentLine,
      currentLine ? "" : "",
      questionForField(field)
    ].join("\n");
  }

  function readyReply() {
    setActiveQuestion("");
    return [
      "### 基础信息已经收齐",
      "",
      "我已经把学期、年级学科、每周课时和活动周同步到右侧。教材目录是可选项，后续可上传或关联知识库。",
      "",
      "---",
      "",
      "**下一步**",
      "",
      "现在可以点击右侧“生成课务安排”，我再根据这些信息查校历周次、扣除活动周，并协商单元课时分配。"
    ].join("\n");
  }

  function replyAfterFilled(field, value) {
    const next = nextFieldAfter(field.key);
    if (!next) return readyReply();
    setActiveQuestion(next.key);
    return [
      `### 已记录：${field.label}`,
      "",
      `我已把“${value || "已补充"}”同步到右侧的${field.label}。`,
      "",
      "---",
      "",
      `**继续确认：${next.label}**`,
      "",
      questionForField(next)
    ].join("\n");
  }

  function startGuidedQuestions(options = {}) {
    const current = options.resume && activeQuestionKey ? fieldByKey(activeQuestionKey) : null;
    const first = options.restart ? basicFields[0] : null;
    const target = current || first || firstMissingField() || basicFields[0];
    if (!target && allBasicInfoFilled()) {
      return { handled: true, done: true, reply: readyReply(), activeKey: "" };
    }
    return { handled: true, done: false, reply: replyForQuestion(target, "我先带你把学期课务信息搭起来"), activeKey: target.key };
  }

  function handleGuidedAnswer(answer) {
    const text = String(answer || "").trim();
    let field = fieldByKey(activeQuestionKey);
    if (!field) field = firstMissingField() || basicFields[0];
    if (!field) return { handled: true, done: true, reply: readyReply(), activeKey: "" };
    setActiveQuestion(field.key);
    if (!text) {
      return { handled: true, done: false, reply: replyForQuestion(field, "这个信息还没补上"), activeKey: field.key };
    }
    const current = filledValue(field.key);
    const useExisting = !!current && /^(沿用|用这个|继续用|保持|不改|不用改)$/.test(text);
    if (field.inputType === "file") {
      if (useExisting) {
        return { handled: true, done: allBasicInfoFilled(), filledKey: field.key, reply: replyAfterFilled(field, current), activeKey: activeQuestionKey };
      }
      return {
        handled: true,
        done: false,
        activeKey: field.key,
        reply: [
          "### 这里需要上传教材目录",
          "",
          "教材目录会影响单元顺序和课时分配，所以我不能只用一句聊天文字替代。",
          "",
          "---",
          "",
          "**请上传教材目录文件**",
          "",
          "请在右侧教材目录处上传目录照片或文档。上传后，我再继续判断是否可以生成课务安排。"
        ].join("\n")
      };
    }
    const value = useExisting ? current : text;
    teacherInputs[field.key] = value;
    writeStoredInputs(teacherInputs);
    return { handled: true, done: allBasicInfoFilled(), filledKey: field.key, reply: replyAfterFilled(field, value), activeKey: activeQuestionKey };
  }

  function handleUploadedField(key, fileName) {
    const field = fieldByKey(key);
    if (!field) return { ...statusAction(), handled: false };
    const shouldReply = activeQuestionKey === key;
    const reply = shouldReply ? replyAfterFilled(field, fileName || "教材目录") : "";
    return { ...statusAction(), handled: shouldReply, reply, done: allBasicInfoFilled(), activeKey: activeQuestionKey };
  }

  function buildFields() {
    return basicFields.map(item => ({
      ...item,
      text: filledValue(item.key),
      value: filledValue(item.key),
      editable: item.inputType !== "file",
      required: item.required !== false,
      status: filledValue(item.key) ? "done" : item.required === false ? "optional" : "warn"
    }));
  }

  function buildGeneratePrompt() {
    const lines = basicFields.map(item => {
      const value = filledValue(item.key);
      if (item.inputType === "file") return `${item.label}：${value ? `已上传 ${value}` : "可选，后续可关联知识库"}`;
      return `${item.label}：${value || "待补充"}`;
    });
    return [
      "请根据右侧基础信息生成学期课务安排，并先做校历周次判断。",
      ...lines,
      "请先生成学期课务日程表候选，再给出单元课时分配和教学工作计划预览。确认前不要进入最终成果包。"
    ].join("\n");
  }

  function statusAction() {
    const ready = allBasicInfoFilled();
    return {
      label: ready ? "生成课务安排" : "待补充",
      ready,
      prompt: buildGeneratePrompt(),
      hint: ready ? "已补齐必填基础信息，可以让小备生成下方内容。" : "请先补齐学期、年级学科、每周课时和活动周。教材目录可选。"
    };
  }

  function demoPrepMap() {
    if (demoStage === "preview") {
      return [
        ["规划类型", "done", "学期规划"],
        ["基础信息", "done", "已完成"],
        ["课务日程", "current", "已生成"],
        ["冲突检查", "pending", "待处理"],
        ["工作计划", "pending", "待预览"],
        ["自动排课", "pending", "待接入"]
      ];
    }
    if (demoStage === "review") {
      return [
        ["规划类型", "done", "学期规划"],
        ["基础信息", "done", "已完成"],
        ["课务日程", "done", "已预览"],
        ["冲突检查", "done", "已检查"],
        ["工作计划", "current", "待确认"],
        ["自动排课", "pending", "待接入"]
      ];
    }
    return state.prepMap.map(item => item.slice());
  }

  function demoStatus() {
    if (demoStage === "preview") return "课务日程预览已生成";
    if (demoStage === "review") return "等待老师确认";
    return allBasicInfoFilled() ? "可生成课务安排" : "等待基础信息";
  }

  function demoImpacts() {
    if (demoStage === "preview") {
      return [
        ["学期课务日程表", "已生成预览候选"],
        ["单元课时分配", "等待老师确认节奏"],
        ["教学工作计划", "待课务日程确认后预览"]
      ];
    }
    if (demoStage === "review") {
      return [
        ["学期课务日程表", "等待老师确认"],
        ["单元课时分配", "可继续调整"],
        ["教学工作计划", "已进入预览区"]
      ];
    }
    return state.impacts.map(row => row.slice());
  }

  function setDemoState(stage) {
    const normalized = /^(empty|filled|preview|review)$/.test(String(stage || "")) ? String(stage) : "input";
    if (normalized === "empty") {
      basicFields.forEach(item => {
        delete teacherInputs[item.key];
      });
      writeDemoStage("empty");
      setActiveQuestion("");
      writeStoredInputs(teacherInputs);
      return statusAction();
    }
    if (normalized === "filled" || normalized === "preview" || normalized === "review") {
      Object.assign(teacherInputs, {
        semester: "2025-2026 学年第一学期",
        gradeSubject: "四年级美术",
        weeklyLessons: "每周 1 节",
        activityWeeks: "创艺节、期末展示周"
      });
      if (!teacherInputs.textbookCatalog) teacherInputs.textbookCatalog = "";
      writeDemoStage(normalized === "filled" ? "input" : normalized);
      setActiveQuestion("");
      writeStoredInputs(teacherInputs);
      return statusAction();
    }
    writeDemoStage("input");
    return statusAction();
  }

  const state = {
    layout: "teachingPlanning",
    workflowLabel: "教学规划",
    componentName: "学期规划",
    taskTitle: "学期规划：等待基础信息",
    taskStatus: "等待协商",
    taskVisualStatus: "warn",
    hideComponentName: true,
    hideIntro: true,
    currentStage: "学期规划",
    pendingItems: "学期格式、年级学科、每周课时、活动周",
    nextStep: "待补充",
    intro: "教学规划先确认规划类型和基础信息，再进入课务日程、冲突检查和工作计划预览。",
    officialLabel: "规划依据",
    officialText: "尚未确认学期、年级学科、每周课时和活动周。",
    candidateLabel: "当前状态",
    candidateText: "先确认基础信息和资料来源，再生成周次课务表候选。",
    prepMap: [
      ["规划类型", "done", "学期规划"],
      ["基础信息", "current", "待补充"],
      ["课务日程", "pending", "待生成"],
      ["冲突检查", "pending", "待处理"],
      ["工作计划", "pending", "待预览"],
      ["自动排课", "pending", "待接入"]
    ],
    fields: buildFields(),
    scheduleRows: [
      ["第1周", "待确认学期起始周、年级学科和教材目录后再排课", "待老师协商", "待估算", "待老师确认", "小备需先查校历，避开开学准备、假期和期末最后 1-2 周", "补充基础信息"]
    ],
    confirmations: [],
    workPlanSections: [
      {
        title: "一、指导思想",
        body: "依据义务教育艺术课程标准和学校学期安排，围绕核心素养、审美感知、艺术表现、创意实践与文化理解组织教学。正式成稿前需要确认年级、学期、教材目录和校历周次，避免生成脱离真实课务的通用计划。"
      },
      {
        title: "二、学情分析",
        body: "学情部分需要结合年级特点填写：低年级更重观察兴趣、材料体验和表达安全感；中年级开始强调观察方法、构图意识和表达理由；高年级可增加主题探究、方案迭代和作品说明。当前等待老师确认年级后再细化。"
      },
      {
        title: "三、教材与单元分析",
        body: "小备会根据老师提供的教材目录或后续知识库目录，识别本学期单元顺序、主题难度、材料准备要求和跨单元关联，再与老师协商每个单元大致课时。"
      },
      {
        title: "四、教学目标与重难点",
        body: "目标不只写知识点，还要写学生能观察到什么、能尝试什么表现方法、能留下什么学习证据。重难点会随年级和教材内容调整，等待基础信息补齐后生成可修改版本。"
      },
      {
        title: "五、教学内容与进度安排",
        body: "进度安排来自上方学期课务日程表。小备会先查校历确定可教学周，再扣除活动周、考试周、期末整理周，最后把教材单元分配到具体周次。"
      },
      {
        title: "六、教学措施",
        body: "根据学段安排观察、示范、材料实验、作品交流和评价反馈。正式版本会写清每类活动如何支撑学习推进，而不是只列活动名称。"
      },
      {
        title: "七、评价方式",
        body: "评价建议会对应学习证据，包括课堂观察、作品过程记录、学生表达、同伴互评和教师反馈。确认教材与课时后，再生成适合本年级的评价语言。"
      }
    ],
    impacts: [
      ["学期课务日程表", "等待基础信息后生成候选"],
      ["单元课时分配", "等待教材目录和老师协商"],
      ["教学工作计划", "引用确认后的课务日程"]
    ],
    actions: []
  };

  window.XIAOBEI_SEMESTER_SCHEDULE_PLANNING_V1 = {
    getFocusState() {
      return {
        ...state,
        fields: buildFields(),
        statusAction: statusAction(),
        demoStage,
        demoStatus: demoStatus(),
        demoControls: true,
        prepMap: demoPrepMap(),
        scheduleRows: state.scheduleRows.map(row => row.slice()),
        confirmations: state.confirmations.slice(),
        workPlanSections: state.workPlanSections.map(item => Array.isArray(item) ? item.slice() : { ...item }),
        impacts: demoImpacts(),
        actions: state.actions.map(row => row.slice())
      };
    },
    updateField(key, value) {
      const field = basicFields.find(item => item.key === key);
      if (!field) return statusAction();
      teacherInputs[key] = String(value || "").trim();
      writeStoredInputs(teacherInputs);
      return statusAction();
    },
    markUploaded(key, fileName) {
      const field = basicFields.find(item => item.key === key && item.inputType === "file");
      if (!field) return statusAction();
      teacherInputs[key] = String(fileName || "").trim();
      writeStoredInputs(teacherInputs);
      return handleUploadedField(key, fileName);
    },
    startGuidedQuestions,
    handleGuidedAnswer,
    hasActiveQuestion() {
      return !!activeQuestionKey && !allBasicInfoFilled();
    },
    getActiveQuestionKey() {
      return activeQuestionKey;
    },
    firstMissingKey() {
      const missing = firstMissingField();
      return missing ? missing.key : "";
    },
    getTeacherInputs() {
      return basicFields.reduce((result, item) => {
        result[item.key] = filledValue(item.key);
        return result;
      }, {});
    },
    getRuntimeState() {
      return {
        state_version: "070B20_semester_frontend_slots_v1",
        fields: basicFields.reduce((result, item) => {
          result[item.key] = filledValue(item.key);
          return result;
        }, {}),
        active_slot: activeQuestionKey,
        missing_slots: basicFields.filter(item => item.required !== false && !filledValue(item.key)).map(item => item.key),
        ready: allBasicInfoFilled()
      };
    },
    syncBackendState(nextState) {
      const state = nextState && typeof nextState === "object" ? nextState : {};
      const fields = state.fields && typeof state.fields === "object" ? state.fields : {};
      let changed = false;
      basicFields.forEach(item => {
        const value = String(fields[item.key] || "").trim();
        if (value && teacherInputs[item.key] !== value) {
          teacherInputs[item.key] = value;
          changed = true;
        }
      });
      if (typeof state.active_slot === "string") setActiveQuestion(state.active_slot);
      if (changed) writeStoredInputs(teacherInputs);
      return statusAction();
    },
    buildGeneratePrompt,
    setDemoState,
    isReady() {
      return allBasicInfoFilled();
    }
  };
})();
