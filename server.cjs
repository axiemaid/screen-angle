const express = require('express');
const path = require('path');
const fs = require('fs');
const multer = require('multer');
const { exec } = require('child_process');

const app = express();
const PORT = 3065;
const ROOT = __dirname;
const OUTPUT = path.join(ROOT, 'output');
const INBOX = path.join(ROOT, 'inbox');
fs.mkdirSync(OUTPUT, { recursive: true });
fs.mkdirSync(INBOX, { recursive: true });

app.use(express.static(path.join(ROOT, 'static')));
app.use('/img', express.static(OUTPUT));
const upload = multer({ dest: INBOX });

app.post('/api/analyze', upload.single('image'), (req, res) => {
  if (!req.file) return res.json({ error: 'No file' });
  const name = req.file.filename;
  const inPath = req.file.path;
  const outPath = path.join(OUTPUT, name + '-fft.png');

  exec(`python3 screen.py "${inPath}" --output "${outPath}"`, { cwd: ROOT, timeout: 30000 }, (err, stdout, stderr) => {
    if (err) return res.json({ error: err.message, output: stdout });
    // Parse angle from output
    const angleMatch = stdout.match(/Angle:\s+(\S+)/);
    const periodMatch = stdout.match(/Period:\s+(\S+)/);
    res.json({
      output: stdout,
      angle: angleMatch ? angleMatch[1] : '?',
      period: periodMatch ? periodMatch[1] : '?',
      fftUrl: `/img/${name}-fft.png`,
    });
  });
});

app.listen(PORT, () => console.log(`Screen Angle: http://localhost:${PORT}`));
