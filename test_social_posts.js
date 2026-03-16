#!/usr/bin/env node
/**
 * Test script to execute approved social media posts
 * This simulates what would happen with MCP servers connected
 */

import { readFileSync } from 'fs';
import { join } from 'path';

const VAULT_ROOT = process.cwd();

// Read the approved posts
const facebookPost = readFileSync(join(VAULT_ROOT, 'Approved/FACEBOOK_POST_2026-02-26T02-05-00.md'), 'utf-8');
const instagramPost = readFileSync(join(VAULT_ROOT, 'Approved/INSTAGRAM_POST_2026-02-26T02-05-00.md'), 'utf-8');
const twitterPost = readFileSync(join(VAULT_ROOT, 'Approved/TWITTER_POST_2026-02-26T02-05-00.md'), 'utf-8');

// Extract post content
function extractContent(markdown, section) {
  const regex = new RegExp(`## ${section}\\n([\\s\\S]*?)(?=\\n##|$)`);
  const match = markdown.match(regex);
  return match ? match[1].trim() : '';
}

const fbContent = extractContent(facebookPost, 'Post Content');
const igContent = extractContent(instagramPost, 'Caption');
const tweetContent = extractContent(twitterPost, 'Tweet Content');

console.log('=== FACEBOOK POST ===');
console.log(fbContent);
console.log('\nCharacter count:', fbContent.length);
console.log('\n=== INSTAGRAM POST ===');
console.log(igContent);
console.log('\nCharacter count:', igContent.length);
console.log('\n=== TWITTER POST ===');
console.log(tweetContent);
console.log('\nCharacter count:', tweetContent.length);
console.log('\n=== NEXT STEPS ===');
console.log('To enable live posting:');
console.log('1. Restart Claude CLI: exit this session and start a new one');
console.log('2. The MCP servers will auto-connect from .claude.json');
console.log('3. Browser windows will open for each platform');
console.log('4. You manually click "Post" to publish');
