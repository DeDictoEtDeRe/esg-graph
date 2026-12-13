// Bilingual i18n resources: English and Traditional Chinese.
import i18n from "i18next";
import LanguageDetector from "i18next-browser-languagedetector";
import { initReactI18next } from "react-i18next";

const resources = {
  en: {
    translation: {
      title: "ESG Adaptive Graph",
      search: "Search nodes…",
      language: "Language",
      english: "English",
      traditionalChinese: "繁體中文",
      filters: "Filters",
      nodeType: "Node type",
      pillar: "Pillar",
      allTypes: "All types",
      allPillars: "All pillars",
      environmental: "Environmental",
      social: "Social",
      governance: "Governance",
      crossCutting: "Cross-cutting",
      nodeDetail: "Node detail",
      neighbours: "Connected nodes",
      noNode: "Select a node to see its details.",
      classification: "Classification",
      mandatory: "MANDATORY",
      recommended: "RECOMMENDED",
      voluntary: "VOLUNTARY",
      notApplicable: "NOT_APPLICABLE",
      jurisdiction: "Jurisdiction",
      reportingPeriod: "Reporting period",
      orgType: "Organization type",
      deadline: "Deadline",
      assurance: "Assurance required",
      yes: "Yes",
      no: "No",
      source: "Source",
      loading: "Loading…",
      noResults: "No matching nodes.",
      nodeCount: "nodes",
      relationship: "Relationship",
      direction: "Direction",
      out: "outgoing",
      incoming: "incoming",
    },
  },
  "zh-TW": {
    translation: {
      title: "ESG 適應性知識圖譜",
      search: "搜尋節點…",
      language: "語言",
      english: "英文",
      traditionalChinese: "繁體中文",
      filters: "篩選",
      nodeType: "節點類型",
      pillar: "面向",
      allTypes: "所有類型",
      allPillars: "所有面向",
      environmental: "環境",
      social: "社會",
      governance: "治理",
      crossCutting: "跨領域",
      nodeDetail: "節點詳情",
      neighbours: "相連節點",
      noNode: "點選節點以檢視詳情。",
      classification: "分類",
      mandatory: "強制",
      recommended: "建議",
      voluntary: "自願",
      notApplicable: "不適用",
      jurisdiction: "司法管轄區",
      reportingPeriod: "報告期間",
      orgType: "組織類型",
      deadline: "期限",
      assurance: "需鑑證",
      yes: "是",
      no: "否",
      source: "來源",
      loading: "載入中…",
      noResults: "沒有相符節點。",
      nodeCount: "節點",
      relationship: "關係",
      direction: "方向",
      out: "向外",
      incoming: "向內",
    },
  },
};

i18n.use(LanguageDetector).use(initReactI18next).init({
  resources,
  supportedLngs: ["en", "zh-TW"],
  fallbackLng: "en",
  detection: {
    order: ["localStorage", "navigator"],
    caches: ["localStorage"],
    convertDetectedLanguage: (lng: string) => {
      const l = (lng || "").toLowerCase();
      if (l.startsWith("zh")) return "zh-TW";
      if (l.startsWith("en")) return "en";
      return l;
    },
  },
});

export default i18n;
