// Svelte imports this node module but only needs it for async rendering,
// which we don't use. The JS engine inside Python doesn't have it.
export class AsyncLocalStorage {}
