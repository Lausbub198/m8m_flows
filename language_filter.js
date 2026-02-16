// Language Filter: Classify videos by language and region
// Copy this code into the 'Language Filter' node
// IMPORTANT: Set node Mode to 'Run Once For All Items'

const channelBatches = $input.all();
const videoItems = $('Extract Video Data').all();
const results = [];

// Create a map of channel descriptions by aggregating all incoming batches
const channelDescMap = new Map();
channelBatches.forEach(batch => {
    if (batch.json.items && Array.isArray(batch.json.items)) {
        batch.json.items.forEach(ch => {
            const chId = ch.id;
            const desc = (ch.snippet?.description || '').toLowerCase();
            const title = (ch.snippet?.title || '').toLowerCase();
            const country = ch.snippet?.country || '';
            const lang = ch.snippet?.defaultLanguage || '';
            const brandDesc = (ch.brandingSettings?.channel?.description || '').toLowerCase();

            channelDescMap.set(chId, {
                description: desc,
                title: title,
                country: country,
                language: lang,
                brandingDescription: brandDesc
            });
        });
    }
});

// Language classification keywords
const dachKeywords = ['deutsch', 'german', 'österreich', 'schweiz', 'austria', 'switzerland', 'dach'];
const dachCountries = ['DE', 'AT', 'CH'];
const dachLanguages = ['de', 'de-DE', 'de-AT', 'de-CH'];

// Process each video exactly once
for (const videoItem of videoItems) {
    const video = videoItem.json;
    const channelId = video.channelId;
    const channelInfo = channelDescMap.get(channelId);

    let regionClass = 'Global';
    let languageScore = 0;

    if (channelInfo) {
        if (dachCountries.includes(channelInfo.country)) languageScore += 3;
        if (dachLanguages.includes(channelInfo.language)) languageScore += 3;

        const searchText = channelInfo.description + ' ' + channelInfo.title + ' ' + channelInfo.brandingDescription;
        dachKeywords.forEach(keyword => {
            if (searchText.includes(keyword)) languageScore += 1;
        });
    }

    const videoText = (video.title || '').toLowerCase() + ' ' + (video.description || '').toLowerCase();
    dachKeywords.forEach(keyword => {
        if (videoText.includes(keyword)) languageScore += 0.5;
    });

    // Use .first() to get config regardless of item pairing
    const config = $('Keyword Configuration').first().json;
    const languageFilter = config.languageFilter || 'dach_prefer';

    if (languageFilter === 'dach_prefer') {
        if (languageScore >= 2) regionClass = 'DACH';
    } else if (languageFilter === 'dach_only') {
        if (languageScore < 2) continue;
        regionClass = 'DACH';
    }

    results.push({
        json: {
            ...video,
            _regionClass: regionClass,
            _languageScore: languageScore
        }
    });
}

console.log(`Language Filter: ${videoItems.length} videos -> ${results.length} results`);

return results;
