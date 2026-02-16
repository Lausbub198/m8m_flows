// Fetch Video Comments (Optimized)
// Refactored to use native fetch() and handle all items in a loop (Run Once For All Items mode)

const items = $input.all();
const results = [];

const maxRetries = 3;
const retryDelay = 2000;

// IMPORTANT: Replace this with your actual YouTube API Key
const apiKey = 'YOUR_API_KEY';

for (const item of items) {
    const videoId = item.json.videoId;
    let attempts = 0;
    let success = false;
    let commentData = { items: [] };

    while (attempts < maxRetries && !success) {
        try {
            attempts++;

            const url = `https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId=${videoId}&maxResults=100&order=relevance&key=${apiKey}`;

            // Using native fetch() which is reliably available in modern n8n versions
            const response = await fetch(url);
            const data = await response.json();

            if (!response.ok) {
                const errorReason = data.error?.errors?.[0]?.reason;

                if (errorReason === 'quotaExceeded') {
                    // Propagate quota error to stop the workflow
                    throw new Error(`YouTube API quota exceeded: ${JSON.stringify(data.error)}`);
                }

                if (errorReason === 'commentsDisabled') {
                    console.log(`Comments disabled for video ${videoId}`);
                    success = true;
                    break;
                }

                if (response.status === 429) {
                    console.log('Rate limited. Waiting before retry...');
                    await new Promise(resolve => setTimeout(resolve, retryDelay * attempts));
                    continue;
                }

                throw new Error(`HTTP ${response.status}: ${JSON.stringify(data.error)}`);
            }

            commentData = data;
            success = true;

        } catch (error) {
            console.error(`Attempt ${attempts} failed for video ${videoId}:`, error.message);

            // Quota error is fatal
            if (error.message.includes('quotaExceeded')) {
                throw error;
            }

            // Other errors: try retry or return empty result if out of retries
            if (attempts >= maxRetries) {
                console.error(`Failed to fetch comments for ${videoId} after ${maxRetries} attempts`);
                commentData = { items: [], error: error.message };
                success = true;
            }
        }
    }

    results.push({
        json: {
            ...item.json,
            _commentData: commentData,
            // Carry forward the comment items for downstream nodes
            items: commentData.items || []
        }
    });
}

return results;
