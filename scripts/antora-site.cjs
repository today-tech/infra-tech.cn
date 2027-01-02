'use strict'

// Keep the project playbooks and their AsciiDoc extensions, including code samples.
module.exports.register = function () {
  const { DOCS_PROJECT: project, DOCS_NAME: name, DOCS_GUIDE: guide, DOCS_BRANCH: branch } = process.env
  const repo = `https://github.com/today-tech/${project}`
  this.on('playbookBuilt', ({ playbook }) => {
    playbook.content.sources[0].editUrl = `${repo}/edit/${branch}/{path}`
    playbook.asciidoc.attributes['primary-site-url'] = playbook.site.url
    playbook.site.title = `${name} 参考手册`
    Object.assign(playbook.site.keys, {
      navbarTitle: name,
      navbarSubtitle: '',
      navbarLogo: 'img/logo.svg',
      navbarHomeUrl: '/index.html',
      navbarLinks: `快速入门 | /${guide}
        Java API | /api/java/index.html
        文档中心 | https://infra-tech.cn/docs/
        GitHub ↗ | ${repo}`,
      icpNumber: '蜀ICP备17031147号-5',
    })
  })

  // The site build already ran generateAntoraResources. Collector only needs to scan.
  this.prependListener('contentAggregated', ({ contentAggregate }) => {
    for (const component of contentAggregate) {
      for (const origin of component.origins) {
        delete origin.descriptor?.ext?.collector?.run
        origin.webUrl = repo
      }
    }
  })

  // Older project checkouts can still supply the previous brand in the generated descriptor and pages.
  this.on('contentAggregated', ({ contentAggregate }) => {
    for (const component of contentAggregate) {
      component.title = name
      for (const file of component.files) {
        if (!file.path.endsWith('.adoc')) continue
        const text = file.contents.toString()
        const branded = text.replace(/\[INFRA Tech\]/gi, '[INFRA Tech]')
          .replace(/TODAY (INFRA (?:Services|Security|LDAP))\b/g, '$1')
          .replace(/^= INFRA LDAP 参考文档$/m, '= INFRA LDAP')
        if (text !== branded) file.contents = Buffer.from(branded)
      }
    }
  })

  this.on('uiLoaded', ({ uiCatalog }) => {
    const related = uiCatalog.getFiles().find(file => file.path === 'partials/related-projects.hbs')
    related.contents = Buffer.from(`<ul class="projects"><li>相关文档<ul class="projects-list">
      <li><a href="/docs/">INFRA Tech 文档中心</a></li>
      <li><a href="https://today-infra.cn/docs/">TODAY Infrastructure ↗</a></li>
    </ul></li></ul>`)
  })
}
