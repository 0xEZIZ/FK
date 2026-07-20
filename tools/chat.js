const OpenAI = require("openai");
const fs = require("fs");
const path = require("path");

// .env-i ýönekeý ýükle (goşmaça kitaphana gerek däl)
try {
  const envPath = path.join(__dirname, "..", ".env");  // repo köki (tools/-dan bir ýokarda)
  for (const line of fs.readFileSync(envPath, "utf-8").split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#") || !t.includes("=")) continue;
    const i = t.indexOf("=");
    const k = t.slice(0, i).trim();
    if (process.env[k] === undefined) process.env[k] = t.slice(i + 1).trim();
  }
} catch (_) {}

const client = new OpenAI({
  baseURL: "https://api.deepseek.com",
  apiKey: process.env.DEEPSEEK_API_KEY
});

const prompt = process.argv.slice(2).join(" ");

async function run() {
  try {
    console.log("Sorag ugradylyar...");

    const res = await client.chat.completions.create({
      model: "deepseek-chat",
      messages: [{ role: "user", content: prompt }]
    });

    console.log(res.choices[0].message.content);
  } catch (err) {
    console.error(err);
  }
}

run();