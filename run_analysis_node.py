
import json
import os

# Load the workflow file
# We don't need to load the workflow file to extract the simple JS anymore as we are rewriting it
# But we will keep the structure of the previous script for consistency

# Load input data
with open('/Users/a7wwiri/Private_Repo/m8m_flows/input_data.json', 'r') as f:
    input_data = json.load(f)

# Wrap input data in simulated n8n object
n8n_input = []
for item in input_data:
    n8n_input.append({'json': item})

# Prepare the JS file with the NEW logic
js_content = f"""
// Equivalent to n8n's $input.all()
const $input = {{
    all: () => {json.dumps(n8n_input, indent=2)}
}};

const results = (function() {{
// The Node code
// ============================================================
// Phase 1: Tool-Erwähnungen zählen, Sentiment-Keywords, Creator-Kategorisierung
// Handles both aggregated format and flat format
// Includes fix for commentsResponse structure and field mapping
// ============================================================
const items = $input.all();
const results = [];

// Unwrap aggregated items: if item has 'data' array, expand into individual video groups
const expandedItems = [];
for (const item of items) {{
  if (item.json.data && Array.isArray(item.json.data)) {{
    const videoGroups = {{}};
    for (const entry of item.json.data) {{
      const vid = entry.videoId || 'unknown';
      if (!videoGroups[vid]) {{
        videoGroups[vid] = {{
          videoId: entry.videoId,
          videoTitle: entry.videoTitle || entry.title, // Map 'title' to 'videoTitle'
          channelTitle: entry.channelTitle,
          channelId: entry.channelId,
          publishedAt: entry.publishedAt,
          subscriberCount: entry.subscriberCount || 0,
          viewCount: entry.viewCount,
          videoLikeCount: entry.videoLikeCount || entry.likeCount, // Map 'likeCount' to 'videoLikeCount'
          totalComments: entry.totalComments || entry.commentCount, // Map 'commentCount'
          searchKeyword: entry.searchKeyword || '',
          description: entry.description || '',
          commentTexts: []
        }};
      }}
      
      // Handle extracted comments
      if (entry.commentText) {{
        videoGroups[vid].commentTexts.push(entry.commentText);
      }}
      // Handle commentsResponse structure (raw API response)
      if (entry.commentsResponse && entry.commentsResponse.items) {{
        entry.commentsResponse.items.forEach(i => {{
            if (i.snippet && i.snippet.topLevelComment && i.snippet.topLevelComment.snippet) {{
                videoGroups[vid].commentTexts.push(i.snippet.topLevelComment.snippet.textDisplay);
            }}
        }});
      }}
    }}
    for (const group of Object.values(videoGroups)) {{
      expandedItems.push({{ json: group }});
    }}
  }} else {{
    // Handle single item (flat structure)
    // We need to normalize it to the expected structure
    const entry = item.json;
    const normalizedItem = {{
        videoId: entry.videoId,
        videoTitle: entry.videoTitle || entry.title,
        channelTitle: entry.channelTitle,
        channelId: entry.channelId,
        publishedAt: entry.publishedAt,
        subscriberCount: entry.subscriberCount || 0,
        viewCount: entry.viewCount,
        videoLikeCount: entry.videoLikeCount || entry.likeCount,
        totalComments: entry.totalComments || entry.commentCount,
        searchKeyword: entry.searchKeyword || '',
        description: entry.description || '',
        commentTexts: []
    }};

    if (entry.commentTexts && Array.isArray(entry.commentTexts)) {{
        normalizedItem.commentTexts = entry.commentTexts;
    }} else if (entry.commentText) {{
        normalizedItem.commentTexts = Array.isArray(entry.commentText) ? entry.commentText : [entry.commentText];
    }} else if (entry.commentsResponse && entry.commentsResponse.items) {{
        entry.commentsResponse.items.forEach(i => {{
            if (i.snippet && i.snippet.topLevelComment && i.snippet.topLevelComment.snippet) {{
                normalizedItem.commentTexts.push(i.snippet.topLevelComment.snippet.textDisplay);
            }}
        }});
    }}
    
    expandedItems.push({{ json: normalizedItem }});
  }}
}}

for (const item of expandedItems) {{
  let commentTexts = item.json.commentTexts || [];

  const videoTitle = (item.json.videoTitle || '').toLowerCase();
  const videoDesc = (item.json.description || '').toLowerCase();
  const channelTitle = item.json.channelTitle || '';

  const toolMentions = {{
    claudeCode: 0, claudeCowork: 0, cursor: 0, replit: 0,
    github_copilot: 0, chatgpt: 0, windsurf: 0, v0: 0,
    bolt: 0, lovable: 0, devin: 0
  }};

  const sentiments = {{ neugier: 0, skepsis: 0, begeisterung: 0, besorgnis: 0 }};

  const topicKeywords = {{
    datenschutz: 0, kosten: 0, halluzinationen: 0, produktivitaet: 0,
    codeQualitaet: 0, sicherheit: 0, noCode: 0
  }};

  commentTexts.forEach(comment => {{
    if (!comment) return;
    const lc = comment.toLowerCase();

    if (lc.match(/claude\s*code|claude-code|claudecode/)) toolMentions.claudeCode++;
    if (lc.match(/claude\s*cowork|claude-cowork|claudecowork/)) toolMentions.claudeCowork++;
    if (lc.includes('cursor')) toolMentions.cursor++;
    if (lc.includes('replit')) toolMentions.replit++;
    if (lc.match(/copilot|github\s*copilot/)) toolMentions.github_copilot++;
    if (lc.match(/chatgpt|chat\s*gpt|gpt-4|gpt-o1|gpt4o/)) toolMentions.chatgpt++;
    if (lc.includes('windsurf')) toolMentions.windsurf++;
    if (lc.match(/\\bv0\\b|vercel\s*v0/)) toolMentions.v0++;
    if (lc.match(/\\bbolt\\b|bolt\.new/)) toolMentions.bolt++;
    if (lc.includes('lovable')) toolMentions.lovable++;
    if (lc.includes('devin')) toolMentions.devin++;

    if (lc.match(/wie|wo|wann|welche|funktioniert|erklär|versteh|\\?/)) sentiments.neugier++;
    if (lc.match(/aber|jedoch|problem|fehler|nicht|schlecht|schwierig|kompliziert|spaghetti/)) sentiments.skepsis++;
    if (lc.match(/super|toll|genial|perfekt|danke|hilft|großartig|hammer|krass|geil|wahnsinn|mega/)) sentiments.begeisterung++;
    if (lc.match(/angst|sorge|verlust|ersetzt|job|gefahr|befürcht|arbeitslos|überflüssig/)) sentiments.besorgnis++;

    if (lc.match(/datenschutz|dsgvo|privacy|gdpr/)) topicKeywords.datenschutz++;
    if (lc.match(/kosten|preis|teuer|günstig|bezahl|subscription|abo/)) topicKeywords.kosten++;
    if (lc.match(/halluzin|falsch|fehler|lüg|erfind|unsinn/)) topicKeywords.halluzinationen++;
    if (lc.match(/produktiv|schnell|effizient|workflow|zeit.*spar/)) topicKeywords.produktivitaet++;
    if (lc.match(/code.*qualität|sauber|wartbar|architektur|clean.*code/)) topicKeywords.codeQualitaet++;
    if (lc.match(/sicherheit|security|vulnerab|schwachstell/)) topicKeywords.sicherheit++;
    if (lc.match(/no.?code|low.?code|ohne.*programm|kein.*coding/)) topicKeywords.noCode++;
  }});

  if (videoTitle.match(/claude\s*code|claude-code/)) toolMentions.claudeCode += 5;
  if (videoTitle.match(/claude\s*cowork|claude-cowork/)) toolMentions.claudeCowork += 5;
  if (videoTitle.includes('cursor')) toolMentions.cursor += 5;
  if (videoTitle.match(/copilot/)) toolMentions.github_copilot += 5;
  if (videoTitle.match(/chatgpt|gpt-4/)) toolMentions.chatgpt += 5;
  if (videoTitle.includes('windsurf')) toolMentions.windsurf += 5;
  if (videoTitle.match(/\\bv0\\b/)) toolMentions.v0 += 5;
  if (videoTitle.match(/\\bbolt\\b/)) toolMentions.bolt += 5;
  if (videoTitle.includes('lovable')) toolMentions.lovable += 5;
  if (videoTitle.includes('replit')) toolMentions.replit += 5;

  let creatorCategory = 'unknown';
  const titleAndDesc = videoTitle + ' ' + videoDesc;
  if (titleAndDesc.match(/architektur|security|code.*review|best.*practice|clean.*code|solid|testing|ci\/cd|devops/)) {{
    creatorCategory = 'experte';
  }} else if (titleAndDesc.match(/startup|saas|schnell|produktiv|workflow|hack|automatisier|side.*project|build.*in|ship.*fast/)) {{
    creatorCategory = 'produktivitaets_hacker';
  }} else if (titleAndDesc.match(/no.?code|low.?code|ohne.*kenntnis|anfänger|beginner|einstieg|einsteiger|lernen|tutorial|kein.*programm/)) {{
    creatorCategory = 'nocode_aufsteiger';
  }}

  const getFirstValue = (val) => Array.isArray(val) ? val[0] : val;

  results.push({{
    json: {{
      videoId: getFirstValue(item.json.videoId),
      videoTitle: getFirstValue(item.json.videoTitle), 
      channelTitle: getFirstValue(item.json.channelTitle),
      channelId: getFirstValue(item.json.channelId),
      publishedAt: getFirstValue(item.json.publishedAt),
      subscriberCount: Number(getFirstValue(item.json.subscriberCount)) || 0,
      viewCount: Number(getFirstValue(item.json.viewCount)) || 0,
      likeCount: Number(getFirstValue(item.json.videoLikeCount || item.json.likeCount)) || 0,
      totalComments: Number(getFirstValue(item.json.totalComments)) || commentTexts.length,
      toolMentions,
      sentiments,
      topicKeywords,
      creatorCategory,
      searchKeyword: getFirstValue(item.json.searchKeyword) || '',
      comments: commentTexts.filter(c => c).slice(0, 50)
    }}
  }});
}}

return results;
// ============================================================
// End of Node code
}})();

console.log(JSON.stringify(results, null, 2));
"""

with open('debug_analysis.js', 'w') as f:
    f.write(js_content)

print(f"Generated debug_analysis.js with UPDATED logic.")
