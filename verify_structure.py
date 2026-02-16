import json
import logging

logging.basicConfig(level=logging.INFO)

try:
    with open('/Users/a7wwiri/Private_Repo/m8m_flows/vibe_coding_dach_research_v3.json', 'r') as f:
        data = json.load(f)

    nodes = {n['name']: n for n in data.get('nodes', [])}

    if "Add Video ID to Comments" in nodes:
        node = nodes["Add Video ID to Comments"]
        params = node.get('parameters', {})
        
        # Check keepOnlySet
        if params.get('keepOnlySet') is True:
             logging.info("SUCCESS: 'keepOnlySet' is True.")
        else:
             logging.error(f"ERROR: 'keepOnlySet' is {params.get('keepOnlySet')}. Expected True.")
        
        # Check values
        values = params.get('values', {}).get('string', [])
        
        has_video_id = False
        has_comments_response = False
        
        for v in values:
            if v['name'] == 'videoId':
                has_video_id = True
            if v['name'] == 'commentsResponse' and v['value'] == '={{ $json }}':
                has_comments_response = True
                
        if has_video_id:
             logging.info("SUCCESS: 'videoId' field found.")
        else:
             logging.error("ERROR: 'videoId' field NOT found.")
             
        if has_comments_response:
             logging.info("SUCCESS: 'commentsResponse' field found with correct value.")
        else:
             logging.error("ERROR: 'commentsResponse' field NOT found or value incorrect.")

    else:
        logging.error("ERROR: 'Add Video ID to Comments' node NOT found.")

except Exception as e:
    logging.error(f"Failed to parse JSON or verify structure: {e}")
