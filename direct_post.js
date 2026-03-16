const { spawn } = require('child_process');
const path = require('path');

const posts = {
  twitter: `🚀 Our AI Employee just hit a major milestone: 100+ tasks automated, saving 5+ hours every week!

From email triage to WhatsApp responses, we're proving that AI + humans = unstoppable productivity.

What would you automate first? 🤔

#AIAutomation #ProductivityHacks`,

  facebook: `🚀 Exciting Milestone Alert! 🚀

We're thrilled to share that our AI Employee system has just completed its 100th automated task!

Over the past few weeks, we've been testing an intelligent automation system that handles repetitive tasks like email triage, WhatsApp message processing, and file organization. The results? We're saving over 5 hours every single week.

But here's what really excites us: this isn't about replacing human workers—it's about empowering them. Our team now spends less time on mundane tasks and more time on strategic work that drives real business value.

**What we've automated so far:**
✅ Email triage and response drafting
✅ WhatsApp message processing
✅ File organization and task planning
✅ Weekly business briefings
✅ Social media content generation

The best part? Every sensitive action still requires human approval. We believe in AI as a collaborative partner, not a replacement.

If you're curious about automation or want to share your own productivity wins, drop a comment below! We'd love to hear what tasks you'd automate first in your business.

Here's to working smarter, not harder! 💪

#AIAutomation #ProductivityTools #BusinessEfficiency #TechInnovation #FutureOfWork`
};

async function callMCP(serverPath, toolName, params) {
  return new Promise((resolve, reject) => {
    const request = {
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: {
        name: toolName,
        arguments: params
      }
    };

    const proc = spawn('node', [serverPath], {
      env: { ...process.env, DRY_RUN: 'false' }
    });

    let output = '';
    let errorOutput = '';

    proc.stdout.on('data', (data) => {
      output += data.toString();
    });

    proc.stderr.on('data', (data) => {
      errorOutput += data.toString();
      console.error(data.toString());
    });

    proc.on('close', (code) => {
      if (code !== 0) {
        reject(new Error(`Process exited with code ${code}\n${errorOutput}`));
      } else {
        try {
          const lines = output.split('\n').filter(l => l.trim());
          const jsonLine = lines.find(l => l.startsWith('{'));
          if (jsonLine) {
            resolve(JSON.parse(jsonLine));
          } else {
            reject(new Error('No JSON response found'));
          }
        } catch (e) {
          reject(e);
        }
      }
    });

    proc.stdin.write(JSON.stringify(request) + '\n');
    proc.stdin.end();
  });
}

async function main() {
  console.log('🚀 Posting to social media...\n');

  try {
    // Post to Twitter
    console.log('📱 Posting to Twitter...');
    const twitterResult = await callMCP(
      path.join(__dirname, 'mcp', 'browser-twitter', 'index.js'),
      'draft_twitter_post',
      { text: posts.twitter, dry_run: false }
    );
    console.log('✓ Twitter:', twitterResult);

    // Post to Facebook
    console.log('\n📘 Posting to Facebook...');
    const fbResult = await callMCP(
      path.join(__dirname, 'mcp', 'browser-fb-ig', 'index.js'),
      'draft_facebook_post',
      { text: posts.facebook, dry_run: false }
    );
    console.log('✓ Facebook:', fbResult);

    console.log('\n✅ All posts completed!');
  } catch (error) {
    console.error('❌ Error:', error.message);
  }
}

main();
