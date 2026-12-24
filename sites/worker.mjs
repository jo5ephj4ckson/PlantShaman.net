// Freebuff Sites worker: serves the static guide from the ASSETS binding.
export default {
  async fetch(request, env) {
    return env.ASSETS.fetch(request);
  },
};
