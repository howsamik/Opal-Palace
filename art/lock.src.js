/* The lock of Opal Palace, for the window in which a passphrase is typed. The words are used here and go nowhere.
   Built with: npm i @noble/hashes @noble/curves @noble/ciphers esbuild
               npx esbuild lock.src.js --bundle --minify --format=iife --target=es2020 --legal-comments=inline --outfile=lock.js
   palace.py makes and reads the same lines: "pass lock", "pass ask" and "pass open". */
import { scryptAsync } from '@noble/hashes/scrypt.js';
import { hkdf } from '@noble/hashes/hkdf.js';
import { sha256 } from '@noble/hashes/sha2.js';
import { x25519 } from '@noble/curves/ed25519.js';
import { gcm } from '@noble/ciphers/aes.js';
const to64 = u => btoa(String.fromCharCode(...u)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');
const from64 = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const rnd = n => crypto.getRandomValues(new Uint8Array(n)), utf = s => new TextEncoder().encode(s), TAG = utf('opal-lock');
/* a line is copied by hand on its way, so it ends with six signs that show a slip */
const sum = s => to64(sha256(utf(s))).slice(0, 6), line = (...a) => { const s = a.map(to64).join('.'); return s + '.' + sum(s); };
const parts = s => { const i = String(s).lastIndexOf('.'); return i > 0 && sum(s.slice(0, i)) === s.slice(i + 1) ? s.slice(0, i).split('.').map(from64) : null; };
/* the same reading as palace.py: accents off, small letters, then only letters and digits */
const letters = t => [...t.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase()].filter(c => /[\p{L}\p{N}]/u.test(c)).join('');
const count = t => [...letters(t)].length;
const kek = (t, salt) => scryptAsync(utf(letters(t)), salt, { N: 2 ** 16, r: 8, p: 1, dkLen: 32 });
/* a new lock: salt, nonce, the locked key, the public half. It opens nothing without the words */
async function make(t) {
  const k = x25519.utils.randomSecretKey(), salt = rnd(16), nonce = rnd(12), w = await kek(t, salt), c = gcm(w, nonce, TAG).encrypt(k), pub = x25519.getPublicKey(k);
  if (to64(x25519.getPublicKey(gcm(w, nonce, TAG).decrypt(c))) !== to64(pub)) throw Error('lock');
  return line(salt, nonce, c, pub);
}
/* opening: the asking chat sends salt, nonce, the locked key and its own one-time public half. The key goes back in an envelope for that half alone */
const ask = s => { const p = parts(s); return p && p.length === 4 && p[3].length === 32 ? p : null; };
async function open(t, s) {
  const [salt, nonce, key, to] = ask(s); let k;
  try { k = gcm(await kek(t, salt), nonce, TAG).decrypt(key); } catch { return null; }
  const e = x25519.utils.randomSecretKey(), n = rnd(12), w = hkdf(sha256, x25519.getSharedSecret(e, to), undefined, utf('opal-envelope'), 32);
  return line(x25519.getPublicKey(e), n, gcm(w, n).encrypt(k));
}
globalThis.opalLock = { letters, count, make, ask: s => !!ask(s), open };
