/** Exclui commits técnicos e opt-outs do cálculo e das notas da versão. */
export function filterCommits(commits) {
  return commits.filter(({ message = "" }) =>
    !message.includes("[skip-cd]") && !/^(Merge branch|merge origin\/)/.test(message));
}

export async function analyzeCommits(config, context) {
  const { analyzeCommits: analyze } = await import("@semantic-release/commit-analyzer");
  return analyze(config, { ...context, commits: filterCommits(context.commits) });
}

export async function generateNotes(config, context) {
  const { generateNotes: generate } = await import("@semantic-release/release-notes-generator");
  return generate(config, { ...context, commits: filterCommits(context.commits) });
}
