// Generic Node.js 18+ adapter; not a Temporal or Cloudflare SDK integration.
export async function dispatch(base, token, request) {
  const r = await fetch(`${base}/dispatch`, {method:"POST", headers:{
    "Content-Type":"application/json", "Authorization":`Bearer ${token}`
  }, body:JSON.stringify(request)});
  const result = await r.json();
  if (!r.ok) throw new Error(result.error);
  return result.result;
}
