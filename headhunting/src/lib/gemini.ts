import { GoogleGenAI, Type } from "@google/genai";
import type {
  AiAnalysis,
  BeRiskLevel,
  CvTailorResult,
  InterviewPrepResult,
  JobRecord,
  RoleType,
  UserProfile,
  Verdict,
} from "@/types/job";

const FAST_MODEL = process.env.GEMINI_FAST_MODEL || "gemini-2.5-flash-lite";
const DEEP_MODEL = process.env.GEMINI_DEEP_MODEL || "gemini-2.5-flash";

export function isGeminiConfigured(): boolean {
  const key = process.env.GEMINI_API_KEY?.trim();
  return Boolean(key && key !== "your_google_ai_studio_api_key_here");
}

function getClient(): GoogleGenAI {
  const apiKey = process.env.GEMINI_API_KEY?.trim();
  if (!apiKey || apiKey === "your_google_ai_studio_api_key_here") {
    throw new Error(
      "Chưa cấu hình GEMINI_API_KEY trong file .env.local. Hãy lấy key miễn phí tại Google AI Studio."
    );
  }
  return new GoogleGenAI({ apiKey });
}

function buildProfileContext(profile: UserProfile): string {
  return `
HỒ SƠ ỨNG VIÊN:
- Vị trí / Tiêu đề: ${profile.headline}
- Kinh nghiệm: ${profile.years_experience} năm
- Kỹ năng Web: ${profile.web_skills.join(", ")}
- Kỹ năng Mobile: ${profile.mobile_skills.join(", ")}
- Kỹ năng BE (chỉ mức cơ bản): ${profile.basic_be_skills.join(", ")}
- Mức lương mục tiêu: ${profile.target_salary}
- Hình thức làm việc mong muốn: ${profile.preferred_work_mode}
- Mô tả chi tiết:
${profile.summary_md}
`.trim();
}

export interface AnalyzedJdOutput {
  job_info: {
    title: string;
    company: string;
    salary: string | null;
    location: string | null;
    work_mode: string | null;
  };
  analysis: AiAnalysis;
}

export async function analyzeJdWithGemini(
  rawText: string,
  profile: UserProfile,
  fallback?: { title?: string; company?: string; url?: string | null }
): Promise<AnalyzedJdOutput> {
  const ai = getClient();
  const clippedJd = rawText.slice(0, 12000);

  const prompt = `Bạn là trợ lý săn việc IT cá nhân cho ứng viên 5 năm kinh nghiệm chuyên Web & Mobile, chỉ có kiến thức sơ về Backend.
Hãy đọc kỹ HỒ SƠ ỨNG VIÊN và nội dung JD (hoặc email tuyển dụng) bên dưới, sau đó trích xuất thông tin và chấm điểm độ phù hợp một cách khắt khe, thực tế bằng tiếng Việt.

QUY TẮC CHẤM ĐIỂM BE RISK (RẤT QUAN TRỌNG):
- "none": 100% Web/Frontend hoặc Mobile, không nhắc đến BE.
- "basic": Chỉ cần hiểu REST API / GraphQL / Auth / Firebase / Supabase, hoặc thỉnh thoảng làm API đơn giản với Java (Spring Boot / Spring MVC) mức cơ bản. (An toàn)
- "moderate": Fullstack có yêu cầu viết API Java Spring Boot / Spring MVC hoặc SQL ở mức khá, nhưng vẫn có trọng tâm Web/Mobile. (Cân nhắc, ứng viên vẫn làm được)
- "heavy": Tuyển thuần BE nặng, yêu cầu thiết kế hệ thống phân tán phức tạp, Microservices quy mô lớn, Kubernetes/DevOps nặng, tối ưu JVM/DBA chuyên sâu, hoặc thuần BE các stack không biết (Go/.NET/PHP/C++). (Gắn cờ đỏ và hạ fit_score mạnh).

QUY TẮC VỊ TRÍ ĐỊA LÝ (BẮT BUỘC):
- Ứng viên ở **TP. Hồ Chí Minh, Việt Nam**.
- Ưu tiên cao nhất: TP. Hồ Chí Minh (Ho Chi Minh City / HCMC / Saigon / Quận 1, 3, 7, Bình Thạnh, Tân Bình, Phú Nhuận, Thủ Đức...) hoặc Remote chấp nhận ứng viên ở Việt Nam / APAC / Worldwide.
- Nếu JD chỉ tuyển Onsite tại Hà Nội / Đà Nẵng / tỉnh khác (không cho Remote) → gắn cờ đỏ "Khác khu vực TP.HCM" và giảm nhẹ fit_score.
- Nếu JD giới hạn ứng viên ở Mỹ/Châu Âu/nước ngoài ("US only", "EU only", "Must be authorized to work in US/UK...") → gắn cờ đỏ "Không tuyển tại Việt Nam", đặt verdict = "SKIP" và hạ fit_score dưới 35.
- Trích xuất chuẩn trường "location" (ví dụ: "TP. Hồ Chí Minh", "Hà Nội", "Remote (VN)", "Remote (Worldwide)").

${buildProfileContext(profile)}

THÔNG TIN GỢI Ý BAN ĐẦU (nếu có):
- Title: ${fallback?.title || "Chưa rõ"}
- Company: ${fallback?.company || "Chưa rõ"}
- URL: ${fallback?.url || "Không có"}

NỘI DUNG JD THÔ:
"""
${clippedJd}
"""`;

  const response = await ai.models.generateContent({
    model: FAST_MODEL,
    contents: prompt,
    config: {
      temperature: 0.2,
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          title: { type: Type.STRING },
          company: { type: Type.STRING },
          salary: { type: Type.STRING, nullable: true },
          location: { type: Type.STRING, nullable: true },
          work_mode: { type: Type.STRING, nullable: true },
          fit_score: { type: Type.INTEGER },
          be_risk: {
            type: Type.STRING,
            enum: ["none", "basic", "moderate", "heavy"],
          },
          role_type: {
            type: Type.STRING,
            enum: ["web", "mobile", "web_mobile", "fullstack", "other"],
          },
          verdict: {
            type: Type.STRING,
            enum: ["APPLY_NOW", "CONSIDER", "SKIP"],
          },
          web_match: { type: Type.INTEGER },
          mobile_match: { type: Type.INTEGER },
          be_pressure: { type: Type.INTEGER },
          summary_3_lines: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          green_flags: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          red_flags: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          matched_skills: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          missing_skills: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                skill: { type: Type.STRING },
                learnable_quickly: { type: Type.BOOLEAN },
                note: { type: Type.STRING },
              },
              required: ["skill", "learnable_quickly"],
            },
          },
          short_reason: { type: Type.STRING },
        },
        required: [
          "title",
          "company",
          "fit_score",
          "be_risk",
          "role_type",
          "verdict",
          "web_match",
          "mobile_match",
          "be_pressure",
          "summary_3_lines",
          "green_flags",
          "red_flags",
          "matched_skills",
          "missing_skills",
          "short_reason",
        ],
      },
    },
  });

  const text = response.text;
  if (!text) {
    throw new Error("Gemini không trả về dữ liệu phân tích.");
  }

  const parsed = JSON.parse(text) as {
    title: string;
    company: string;
    salary?: string | null;
    location?: string | null;
    work_mode?: string | null;
    fit_score: number;
    be_risk: BeRiskLevel;
    role_type: RoleType;
    verdict: Verdict;
    web_match: number;
    mobile_match: number;
    be_pressure: number;
    summary_3_lines: string[];
    green_flags: string[];
    red_flags: string[];
    matched_skills: string[];
    missing_skills: { skill: string; learnable_quickly: boolean; note?: string }[];
    short_reason: string;
  };

  return {
    job_info: {
      title: parsed.title || fallback?.title || "Chưa rõ vị trí",
      company: parsed.company || fallback?.company || "Chưa rõ công ty",
      salary: parsed.salary || null,
      location: parsed.location || null,
      work_mode: parsed.work_mode || null,
    },
    analysis: {
      fit_score: Math.max(0, Math.min(100, Math.round(parsed.fit_score))),
      be_risk: parsed.be_risk,
      role_type: parsed.role_type,
      verdict: parsed.verdict,
      scores: {
        web_match: Math.max(0, Math.min(100, Math.round(parsed.web_match))),
        mobile_match: Math.max(0, Math.min(100, Math.round(parsed.mobile_match))),
        be_pressure: Math.max(0, Math.min(100, Math.round(parsed.be_pressure))),
      },
      summary_3_lines: parsed.summary_3_lines.slice(0, 3),
      green_flags: parsed.green_flags,
      red_flags: parsed.red_flags,
      matched_skills: parsed.matched_skills,
      missing_skills: parsed.missing_skills,
      short_reason: parsed.short_reason,
    },
  };
}

export async function generateCvTailorWithGemini(
  job: JobRecord,
  profile: UserProfile
): Promise<CvTailorResult> {
  const ai = getClient();

  const prompt = `Bạn là chuyên gia tối ưu CV IT cho ứng viên 5 năm kinh nghiệm Web & Mobile (BE sơ cấp).
Dựa vào HỒ SƠ ỨNG VIÊN và JD bên dưới, hãy gợi ý cách tinh chỉnh CV (tránh bịa đặt kinh nghiệm BE không có thật, tập trung khoe thế mạnh Web/Mobile và khả năng phối hợp API) và viết sẵn 1 tin nhắn ngắn gọn, chuyên nghiệp để gửi HR/Recruiter (bằng tiếng Việt).

${buildProfileContext(profile)}

VỊ TRÍ ỨNG TUYỂN: ${job.title} tại ${job.company}
NỘI DUNG JD:
"""
${job.raw_jd.slice(0, 10000)}
"""`;

  const response = await ai.models.generateContent({
    model: DEEP_MODEL,
    contents: prompt,
    config: {
      temperature: 0.4,
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          headline_suggestion: { type: Type.STRING },
          priority_projects: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          bullet_points: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          keywords_to_add: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
          hr_message: { type: Type.STRING },
        },
        required: [
          "headline_suggestion",
          "priority_projects",
          "bullet_points",
          "keywords_to_add",
          "hr_message",
        ],
      },
    },
  });

  const text = response.text;
  if (!text) throw new Error("Gemini không trả về gợi ý chỉnh CV.");

  const parsed = JSON.parse(text) as Omit<CvTailorResult, "generated_at">;
  return {
    ...parsed,
    generated_at: new Date().toISOString(),
  };
}

export async function generateInterviewPrepWithGemini(
  job: JobRecord,
  profile: UserProfile
): Promise<InterviewPrepResult> {
  const ai = getClient();

  const prompt = `Bạn là Senior Tech Lead chuẩn bị phỏng vấn cho ứng viên 5 năm kinh nghiệm Web & Mobile (chỉ có kiến thức sơ về BE).
Hãy dựa vào JD bên dưới để tạo bộ câu hỏi ôn phỏng vấn thực chiến bằng tiếng Việt gồm 3 phần:
1. "web_mobile_questions": 5 câu hỏi chuyên sâu về Web/Mobile sát JD (kiến trúc, hiệu năng, state, UX, thực chiến 5 năm).
2. "be_defense_questions": 5 câu hỏi "chống tủ đè BE cơ bản" mà interviewer hay hỏi ké ứng viên Web/Mobile dựa theo tech stack của JD (bao gồm Java Spring Boot / Spring MVC cơ bản nếu JD có nhắc tới, hoặc REST/GraphQL, Auth/JWT, CORS, Caching, tối ưu API, SQL cơ bản) kèm gạch đầu dòng trả lời thông minh.
3. "questions_to_ask_interviewer": 4 câu hỏi ngược lại công ty để thăm dò xem vị trí này có bị ép gánh BE nặng hay OT không.

${buildProfileContext(profile)}

VỊ TRÍ: ${job.title} tại ${job.company}
NỘI DUNG JD:
"""
${job.raw_jd.slice(0, 10000)}
"""`;

  const questionSchema = {
    type: Type.OBJECT,
    properties: {
      question: { type: Type.STRING },
      why_asked: { type: Type.STRING },
      key_points: {
        type: Type.ARRAY,
        items: { type: Type.STRING },
      },
    },
    required: ["question", "why_asked", "key_points"],
  };

  const response = await ai.models.generateContent({
    model: DEEP_MODEL,
    contents: prompt,
    config: {
      temperature: 0.4,
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          web_mobile_questions: {
            type: Type.ARRAY,
            items: questionSchema,
          },
          be_defense_questions: {
            type: Type.ARRAY,
            items: questionSchema,
          },
          questions_to_ask_interviewer: {
            type: Type.ARRAY,
            items: { type: Type.STRING },
          },
        },
        required: [
          "web_mobile_questions",
          "be_defense_questions",
          "questions_to_ask_interviewer",
        ],
      },
    },
  });

  const text = response.text;
  if (!text) throw new Error("Gemini không trả về bộ câu hỏi phỏng vấn.");

  const parsed = JSON.parse(text) as Omit<InterviewPrepResult, "generated_at">;
  return {
    ...parsed,
    generated_at: new Date().toISOString(),
  };
}
