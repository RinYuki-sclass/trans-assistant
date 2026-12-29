import Parser from "rss-parser";
import type { RawCandidateJob } from "./gmail";

const rssParser = new Parser({ timeout: 15000 });

function stripHtml(html: string): string {
  return html
    .replace(/<style[^>]*>[\s\S]*?<\/style>/gi, " ")
    .replace(/<script[^>]*>[\s\S]*?<\/script>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim();
}

async function fetchRemoteOk(limit = 25): Promise<RawCandidateJob[]> {
  const res = await fetch("https://remoteok.com/api", {
    headers: { "User-Agent": "HeadhuntingLocalTool/1.0" },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`RemoteOK HTTP ${res.status}`);
  const data = (await res.json()) as Array<{
    position?: string;
    company?: string;
    url?: string;
    apply_url?: string;
    description?: string;
    tags?: string[];
    location?: string;
    salary_min?: number;
    salary_max?: number;
  }>;

  const jobs = data.slice(1, limit + 1);
  return jobs
    .filter((j) => j.position)
    .map((j) => {
      const salary =
        j.salary_min || j.salary_max
          ? `$${j.salary_min || "?"} - $${j.salary_max || "?"}`
          : null;
      const tags = (j.tags || []).join(", ");
      const desc = stripHtml(j.description || "");
      return {
        source: "rss:remoteok",
        title: j.position!,
        company: j.company || "RemoteOK Company",
        url: j.url || j.apply_url || null,
        salary,
        location: j.location || "Remote",
        rawText: `Title: ${j.position}\nCompany: ${j.company}\nLocation: ${j.location || "Remote"}\nSalary: ${salary || "N/A"}\nTags: ${tags}\n\n${desc}`,
      };
    });
}

async function fetchRemotive(limit = 25): Promise<RawCandidateJob[]> {
  const res = await fetch(
    "https://remotive.com/api/remote-jobs?category=software-dev&limit=" + limit,
    {
      headers: { "User-Agent": "HeadhuntingLocalTool/1.0" },
      cache: "no-store",
    }
  );
  if (!res.ok) throw new Error(`Remotive HTTP ${res.status}`);
  const data = (await res.json()) as {
    jobs?: Array<{
      title?: string;
      company_name?: string;
      url?: string;
      salary?: string;
      candidate_required_location?: string;
      tags?: string[];
      description?: string;
    }>;
  };

  return (data.jobs || [])
    .filter((j) => j.title)
    .map((j) => ({
      source: "rss:remotive",
      title: j.title!,
      company: j.company_name || "Remotive Company",
      url: j.url || null,
      salary: j.salary || null,
      location: j.candidate_required_location || "Remote",
      rawText: `Title: ${j.title}\nCompany: ${j.company_name}\nLocation: ${j.candidate_required_location || "Remote"}\nSalary: ${j.salary || "N/A"}\nTags: ${(j.tags || []).join(", ")}\n\n${stripHtml(j.description || "")}`,
    }));
}

async function fetchWeWorkRemotely(limit = 20): Promise<RawCandidateJob[]> {
  const feed = await rssParser.parseURL(
    "https://weworkremotely.com/categories/remote-front-end-programming-jobs.rss"
  );
  return (feed.items || []).slice(0, limit).map((item) => {
    const rawTitle = item.title || "Frontend Position";
    const [company, ...rest] = rawTitle.split(":");
    const title = rest.length > 0 ? rest.join(":").trim() : rawTitle;
    const companyName = rest.length > 0 ? company.trim() : "WWR Company";
    const desc = stripHtml(item.content || item.contentSnippet || "");
    return {
      source: "rss:wwr",
      title,
      company: companyName,
      url: item.link || null,
      location: "Remote",
      rawText: `Title: ${title}\nCompany: ${companyName}\nLocation: Remote\n\n${desc}`,
    };
  });
}

function isVietnamFriendlyRemote(location: string | null | undefined): boolean {
  if (!location) return true;
  const loc = location.toLowerCase().trim();
  if (!loc) return true;

  const allow = [
    "vietnam",
    "việt nam",
    "ho chi minh",
    "hồ chí minh",
    "hcm",
    "saigon",
    "apac",
    "asia",
    "southeast asia",
    "worldwide",
    "anywhere",
    "global",
    "all locations",
  ];
  if (allow.some((k) => loc.includes(k))) return true;

  const blockOnly = [
    "usa",
    "us only",
    "united states",
    "u.s.",
    "canada",
    "uk only",
    "united kingdom",
    "europe",
    "eu only",
    "emea",
    "germany",
    "france",
    "latam",
    "latin america",
    "brazil",
    "australia",
    "india only",
    "philippines only",
    "poland",
    "spain",
  ];
  if (blockOnly.some((k) => loc.includes(k))) return false;

  return true;
}

export async function fetchPublicFeeds(
  enabledSources: string[]
): Promise<{ jobs: RawCandidateJob[]; errors: string[] }> {
  const jobs: RawCandidateJob[] = [];
  const errors: string[] = [];

  const tasks: Array<{ key: string; fn: () => Promise<RawCandidateJob[]> }> = [
    { key: "remoteok", fn: () => fetchRemoteOk(25) },
    { key: "remotive", fn: () => fetchRemotive(25) },
    { key: "wwr", fn: () => fetchWeWorkRemotely(20) },
  ];

  for (const task of tasks) {
    if (!enabledSources.includes(task.key)) continue;
    try {
      const items = await task.fn();
      jobs.push(...items.filter((j) => isVietnamFriendlyRemote(j.location)));
    } catch (err) {
      errors.push(
        `${task.key}: ${err instanceof Error ? err.message : String(err)}`
      );
    }
  }

  return { jobs, errors };
}
