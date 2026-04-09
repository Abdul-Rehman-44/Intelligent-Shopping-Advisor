const { spawn } = require('child_process');
const net = require('net');
const path = require('path');

const DEFAULT_PORT = Number(process.env.PORT) || 3000;
const MAX_PORT = DEFAULT_PORT + 20;

function isPortAvailable(port) {
  return new Promise((resolve) => {
    const server = net.createServer();

    server.once('error', (err) => {
      server.close(() => resolve(false));
    });

    server.once('listening', () => {
      server.close(() => resolve(true));
    });

    server.listen(port);
  });
}

async function findAvailablePort(startPort) {
  for (let port = startPort; port <= MAX_PORT; port += 1) {
    if (await isPortAvailable(port)) return port;
  }
  throw new Error(`No available port found between ${startPort} and ${MAX_PORT}`);
}

(async () => {
  const port = await findAvailablePort(DEFAULT_PORT);
  if (port !== DEFAULT_PORT) {
    console.log(`Port ${DEFAULT_PORT} is in use; starting frontend on ${port} instead.`);
  }

  if (process.platform === 'win32') {
    const nextCmd = path.resolve(__dirname, '..', 'node_modules', '.bin', 'next.cmd');
    const child = spawn('cmd.exe', ['/c', nextCmd, 'dev', '-p', String(port)], {
      stdio: 'inherit',
    });

    child.on('exit', (code) => {
      process.exit(code);
    });
    return;
  }

  const nextBin = path.resolve(__dirname, '..', 'node_modules', '.bin', 'next');
  const child = spawn(nextBin, ['dev', '-p', String(port)], {
    stdio: 'inherit',
  });

  child.on('exit', (code) => {
    process.exit(code);
  });
})();
