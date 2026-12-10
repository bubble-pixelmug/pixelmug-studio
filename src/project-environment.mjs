const managedNames = new Set([
  'BOT_TOKEN', 'BOT_API_BASE_URL', 'SERVE_WEBAPP', 'WEBAPP_HOST', 'WEBAPP_PORT', 'WEBAPP_URL',
  'POLLING_PORT', 'NODE_PATH', 'NODE_OPTIONS', 'NODE_ENV',
]);

export class ProjectEnvironment {
  #projects = new Map();
  #redactions = new Set();

  entries(project) {
    return [...(this.#projects.get(project)?.values() || [])].map(({ name, value, secret }) =>
      secret ? { name, secret, isSet: true } : { name, value, secret, isSet: true });
  }

  values(project) {
    return Object.fromEntries([...this.#projects.get(project)?.values() || []].map(({ name, value }) => [name, value]));
  }

  secretValues(project) {
    return [...(this.#projects.get(project)?.values() || [])].filter(row => row.secret).map(row => row.value);
  }

  get secrets() { return [...this.#redactions]; }

  clear() {
    this.#projects.clear();
    this.#redactions.clear();
  }

  update(project, { action, originalName, name, value, secret }) {
    const rows = this.#projects.get(project) || new Map();
    const original = rows.get(originalName);
    if (originalName !== undefined && !original) throw new Error('环境变量已变化，请刷新后重试。');
    if (action === 'remove' && original) {
      rows.delete(originalName);
      if (!rows.size) this.#projects.delete(project);
      return;
    }
    if (action !== 'save' || typeof name !== 'string' || typeof secret !== 'boolean') {
      throw new Error('环境变量配置无效。');
    }
    name = name.trim();
    if (!/^[A-Z][A-Z0-9_]*$/.test(name)) throw new Error('变量名必须以大写字母开头，只能包含大写字母、数字和下划线。');
    if (managedNames.has(name) || /^(STUDIO_|PIXELMUG_)/.test(name)) throw new Error('此环境变量由 Studio 管理。');
    if (name !== originalName && rows.has(name)) throw new Error('此环境变量已经存在。');
    if (value === undefined && original?.secret && secret) value = original.value;
    if (typeof value !== 'string' || /[\r\n\0]/.test(value)) throw new Error('请输入单行环境变量值。');
    if (secret && !value) throw new Error('请输入密钥值。');
    if (originalName !== name) rows.delete(originalName);
    rows.set(name, { name, value, secret });
    this.#projects.set(project, rows);
    if (secret) this.#redactions.add(value);
  }
}
