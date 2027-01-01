'use strict'

// Keep the project playbooks and their AsciiDoc extensions, including code samples.
module.exports.register = function () {
  const { DOCS_PROJECT: project, DOCS_GUIDE: guide, DOCS_BRANCH: branch } = process.env
  const repo = `https://github.com/today-tech/${project}`
  this.on('playbookBuilt', ({ playbook }) => {
    playbook.content.sources[0].editUrl = `${repo}/edit/${branch}/{path}`
    playbook.asciidoc.attributes['primary-site-url'] = playbook.site.url
    Object.assign(playbook.site.keys, {
      navbarTitle: 'TODAY',
      navbarSubtitle: project.replace('-', ' ').toUpperCase(),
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
      for (const file of component.files) {
        if (!file.path.endsWith('.adoc')) continue
        const text = file.contents.toString()
        const branded = text.replace(/\[INFRA Tech\]/gi, '[INFRA Tech]')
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
