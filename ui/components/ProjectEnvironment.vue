<script setup>
import { ref } from 'vue';
import { t, serviceMessage } from '../i18n.js';

const props = defineProps({ entries: Array, disabled: Boolean, update: Function });
const draft = ref(null);
const saving = ref(false);
const error = ref('');

function edit(entry) {
  error.value = '';
  draft.value = { originalName: entry?.name, wasSecret: entry?.secret, name: entry?.name ?? '',
    secret: entry?.secret ?? false, value: entry?.value ?? '' };
}

function toggleSecret(event) {
  draft.value.secret = event.target.checked;
  if (!draft.value.secret) draft.value.value = '';
}

async function update(change) {
  saving.value = true;
  error.value = '';
  try {
    await props.update(change);
    draft.value = null;
  } catch (cause) {
    error.value = cause.message;
  } finally {
    saving.value = false;
  }
}

function save() {
  const { originalName, name, value, secret, wasSecret } = draft.value;
  void update({ action: 'save', originalName, name, secret, value: wasSecret && secret && !value ? undefined : value });
}
</script>

<template>
  <section class="project-environment">
    <div class="environment-heading">
      <h3>{{ t('运行环境变量') }}</h3>
      <button type="button" :disabled="disabled || saving || !!draft" @click="edit()">{{ t('添加变量') }}</button>
    </div>
    <p class="subtle">{{ t('变量仅在本次 Studio 会话中保留，在下次启动或发布时生效。') }}</p>
    <div class="environment-table">
      <table>
        <thead><tr><th scope="col">{{ t('变量名') }}</th><th scope="col">{{ t('变量值') }}</th><th scope="col">{{ t('密钥') }}</th><th scope="col">{{ t('操作') }}</th></tr></thead>
        <tbody>
          <tr v-for="entry in entries" :key="entry.name">
            <th scope="row"><code>{{ entry.name }}</code></th>
            <td><span v-if="entry.secret">{{ t('已设置') }}</span><code v-else>{{ entry.value }}</code></td>
            <td>{{ entry.secret ? '✓' : '—' }}</td>
            <td><div class="environment-actions">
              <button type="button" :disabled="disabled || saving || !!draft" @click="edit(entry)">{{ t('编辑') }}</button>
              <button type="button" :disabled="disabled || saving || !!draft" @click="update({action:'remove',originalName:entry.name})">{{ t('删除') }}</button>
            </div></td>
          </tr>
          <tr v-if="!entries?.length"><td colspan="4" class="subtle">{{ t('未添加运行环境变量。') }}</td></tr>
        </tbody>
      </table>
    </div>
    <form v-if="draft" class="environment-editor" @submit.prevent="save">
      <label>{{ t('变量名') }}<input v-model="draft.name" placeholder="MY_VARIABLE" required autocapitalize="off" autocomplete="off" :disabled="disabled || saving"></label>
      <label>{{ t('变量值') }}<input v-model="draft.value" :type="draft.secret ? 'password' : 'text'" :required="draft.secret && !draft.wasSecret" :placeholder="draft.wasSecret && draft.secret ? t('已设置，输入新值可替换') : undefined" autocomplete="off" spellcheck="false" :disabled="disabled || saving"></label>
      <label class="environment-secret"><input type="checkbox" :checked="draft.secret" :disabled="disabled || saving" @change="toggleSecret">{{ t('密钥') }}</label>
      <div class="environment-actions">
        <button class="primary" type="submit" :disabled="disabled || saving">{{ t('保存') }}</button>
        <button type="button" :disabled="saving" @click="draft = null; error = ''">{{ t('取消') }}</button>
      </div>
    </form>
    <p v-if="error" role="alert">{{ serviceMessage(error) }}</p>
  </section>
</template>

<style scoped>
.project-environment { margin-top: 20px; padding-top: 12px; border-top: 1px solid var(--line, #dce5f1); }
.environment-heading { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; justify-content: space-between; }
.environment-heading h3 { margin: 0; }
.environment-table { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 8px; border-bottom: 1px solid var(--line, #dce5f1); text-align: start; vertical-align: middle; overflow-wrap: anywhere; }
.environment-actions { display: flex; flex-wrap: wrap; gap: 6px; }
.environment-editor { display: flex; align-items: end; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
.environment-editor > label:not(.environment-secret) { flex: 1 1 160px; }
.environment-secret { display: flex; align-items: center; gap: 6px; }
.environment-secret input { width: auto; }
</style>
