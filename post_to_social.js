const fs = require('fs');
const path = require('path');

// Read post files
const facebookPost = fs.readFileSync(path.join(__dirname, 'Done', 'FACEBOOK_POST_2026-02-26T02-05-00.md'), 'utf8');
const twitterPost = fs.readFileSync(path.join(__dirname, 'Done', 'TWITTER_POST_2026-02-26T02-05-00.md'), 'utf8');
const instagramPost = fs.readFileSync(path.join(__dirname, 'Done', 'INSTAGRAM_POST_2026-02-26T02-05-00.md'), 'utf8');

// Extract content from markdown
function extractContent(markdown, section) {
  const regex = new RegExp(`## ${section}\\n([\\s\\S]*?)(?=\\n##|$)`, 'm');
  const match = markdown.match(regex);
  return match ? match[1].trim() : '';
}

// Facebook content
const fbContent = extractContent(facebookPost, 'Post Content');
console.log('=== FACEBOOK POST ===');
console.log(fbContent);
console.log('\n');

// Twitter content
const twitterContent = extractContent(twitterPost, 'Tweet Content');
console.log('=== TWITTER POST ===');
console.log(twitterContent);
console.log('\n');

// Instagram content
const igCaption = extractContent(instagramPost, 'Caption');
const igHashtags = extractContent(instagramPost, 'Hashtags');
console.log('=== INSTAGRAM POST ===');
console.log(igCaption);
console.log('\n' + igHashtags);
console.log('\n');

console.log('=== INSTRUCTIONS ===');
console.log('To post these to social media:');
console.log('1. Copy the content above');
console.log('2. Manually post to each platform, OR');
console.log('3. Run the MCP servers with: node mcp/browser-fb-ig/index.js');
console.log('   and: node mcp/browser-twitter/index.js');
