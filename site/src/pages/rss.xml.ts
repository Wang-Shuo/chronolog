import type { APIRoute } from "astro";
import { loadSiteData } from "../lib/data";
import { absUrl, escapeXml, formatRange } from "../lib/format";

export const GET: APIRoute = () => {
  const data = loadSiteData();
  const siteLink = absUrl("/");
  const selfLink = absUrl("/rss.xml");

  const itemsXml = data.weeklyIssues
    .map((issue) => {
      const link = absUrl(`/weekly/${issue.week}`);
      const pubDate = new Date(`${issue.published || "2026-12-07"}T00:00:00Z`).toUTCString();
      const bullets = issue.items
        .map(
          (it) =>
            `<li><strong>${escapeXml(it.product.name)}</strong>：${escapeXml(it.change.title)}（${it.change.date}，<a href="${escapeXml(it.release.url)}">官方原文</a>）</li>`
        )
        .join("");
      const desc = `<p>${escapeXml(issue.lede)}</p><ul>${bullets}</ul>`;
      return [
        "    <item>",
        `      <title>${escapeXml(`第 ${issue.issue_number} 期：${issue.headline}`)}</title>`,
        `      <link>${escapeXml(link)}</link>`,
        `      <guid isPermaLink="true">${escapeXml(link)}</guid>`,
        `      <pubDate>${pubDate}</pubDate>`,
        `      <description><![CDATA[${desc}]]></description>`,
        `      <category>${escapeXml(formatRange(issue.range[0], issue.range[1]))}</category>`,
        "    </item>",
      ].join("\n");
    })
    .join("\n");

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>ChronoLog 周报</title>
    <link>${escapeXml(siteLink)}</link>
    <atom:link href="${escapeXml(selfLink)}" rel="self" type="application/rss+xml" />
    <description>AI 编程工具、Agent 编排层与通用助手的每周能力变化（事实与观点严格分离）</description>
    <language>zh-CN</language>
${itemsXml}
  </channel>
</rss>
`;

  return new Response(xml, {
    headers: { "Content-Type": "application/rss+xml; charset=utf-8" },
  });
};
