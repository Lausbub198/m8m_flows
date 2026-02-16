// API Usage Monitor - Track quota usage
// Copy this code into the 'Monitor API Usage (Search)' node

const items = $input.all();
const checkpoint = $('Load Checkpoint').first().json || { apiQuotaUsed: 0 };

// YouTube API quota costs:
// - search.list: 100 units
// - videos.list: 1 unit
// - commentThreads.list: 1 unit
// - channels.list: 1 unit

// Count unique keywords to determine number of search requests
// This ensures we count requests initiated, not result items returned
const standardKeywords = $('Split Keywords').all();
const dachKeywords = $('Split DACH Keywords').all();
const searchCalls = standardKeywords.length + dachKeywords.length;

const quotaUsed = searchCalls * 100; // Each search request costs 100 units

const totalQuota = checkpoint.apiQuotaUsed + quotaUsed;
const dailyLimit = 10000; // YouTube default quota

const usage = {
    currentCallQuota: quotaUsed,
    totalQuotaUsed: totalQuota,
    dailyLimit: dailyLimit,
    percentUsed: Math.round((totalQuota / dailyLimit) * 100),
    remainingQuota: dailyLimit - totalQuota,
    timestamp: new Date().toISOString()
};

console.log(`API Usage: ${usage.percentUsed}% (${totalQuota}/${dailyLimit} units)`);

if (totalQuota >= dailyLimit * 0.9) {
    console.warn('WARNING: Approaching API quota limit (90%)');
}

if (totalQuota >= dailyLimit) {
    throw new Error(`YouTube API quota exceeded: ${totalQuota}/${dailyLimit} units used`);
}

return items.map(item => ({
    json: {
        ...item.json,
        _apiUsage: usage
    }
}));
