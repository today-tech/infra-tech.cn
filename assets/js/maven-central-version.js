(async () => {
  const version = document.querySelector('#maven-central-plugin-version');
  const endpoint = 'https://img.shields.io/maven-central/v/cn.infra-tech.maven-central-publishing/cn.infra-tech.maven-central-publishing.gradle.plugin.json?filter=%21%2A-%2A';

  try {
    const response = await fetch(endpoint, {
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) return;

    const { value } = await response.json();
    const match = typeof value === 'string' && /^v?([0-9]+\.[0-9]+\.[0-9]+)$/.exec(value);
    if (match) version.textContent = match[1];
  } catch {
    // Keep the placeholder and the link to Maven Central if the lookup fails.
  }
})();
