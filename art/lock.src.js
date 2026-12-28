import { scryptAsync } from '@noble/hashes/scrypt.js';
import { hkdf } from '@noble/hashes/hkdf.js';
import { sha256 } from '@noble/hashes/sha2.js';
import { x25519 } from '@noble/curves/ed25519.js';
import { gcm } from '@noble/ciphers/aes.js';
const b64 = u => btoa(String.fromCharCode(...u)), un = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const rnd = n => crypto.getRandomValues(new Uint8Array(n)), utf = s => new TextEncoder().encode(s);
/* the same reading as palace.py: accents off, small letters, then only letters and digits */
const letters = t => [...t.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase()].filter(c => /[\p{L}\p{N}]/u.test(c)).join('');
const count = t => [...letters(t)].length;
const kek = (t, salt, tick) => scryptAsync(utf(letters(t)), salt, { N: 2 ** 16, r: 8, p: 1, dkLen: 32, onProgress: tick });
/* a new lock: only this leaves the card, and it opens nothing without the words */
async function make(t, tick) {
  const k = x25519.utils.randomSecretKey ? x25519.utils.randomSecretKey() : x25519.utils.randomPrivateKey(), salt = rnd(16), nonce = rnd(12);
  return { v: 1, salt: b64(salt), nonce: b64(nonce), key: b64(gcm(await kek(t, salt, tick), nonce, utf('opal-lock')).encrypt(k)), public: b64(x25519.getPublicKey(k)) };
}
/* opening: the card proves the words, then hands the key over in an envelope that only the asking chat can open */
async function open(t, lock, to, tick) {
  let k; try { k = gcm(await kek(t, un(lock.salt), tick), un(lock.nonce), utf('opal-lock')).decrypt(un(lock.key)); } catch { return null; }
  const e = x25519.utils.randomSecretKey ? x25519.utils.randomSecretKey() : x25519.utils.randomPrivateKey(), nonce = rnd(12);
  const key = hkdf(sha256, x25519.getSharedSecret(e, un(to)), undefined, utf('opal-envelope'), 32);
  return b64(x25519.getPublicKey(e)) + '.' + b64(nonce) + '.' + b64(gcm(key, nonce).encrypt(k));
}
globalThis.opalLock = { letters, count, make, open };
