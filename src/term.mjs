const ESC = '\x1b';
const useColor = Boolean(process.stdout.isTTY) && !process.env.NO_COLOR;

export const bold = (s) => (useColor ? `${ESC}[1m${s}${ESC}[0m` : s);
export const green = (s) => (useColor ? `${ESC}[32m${s}${ESC}[0m` : s);
export const yellow = (s) => (useColor ? `${ESC}[33m${s}${ESC}[0m` : s);
export const dim = (s) => (useColor ? `${ESC}[2m${s}${ESC}[0m` : s);
export const red = (s) => (useColor ? `${ESC}[31m${s}${ESC}[0m` : s);
