import { parseArgs } from 'node:util';
import { readLoopbackProvider, startLoopbackDemo } from './demo-loopback.mjs';

const { values } = parseArgs({ options: { provider: { type: 'string' } } });
const model = values.provider ? await readLoopbackProvider(values.provider) : null;
const demo = await startLoopbackDemo(model);
try {
  console.log(`\n临时示例库   ${demo.origin}/?sample=review\n账号   ${demo.auth.username}\n本次临时密码   ${demo.auth.password}`);
  console.log(model ? '选择问题，再点「问 AI」。推理请求仅发给指定的本机接口。' :
    '打开 AI 问答实录 → 点回答里的引文 → 核对笔记或摘录。这里仅回放示例，不调用模型。');
  console.log('只使用示例数据。按 Ctrl+C 停止并移除此临时库，导出的文件会保留。');
  await new Promise(resolve => {
    process.once('SIGINT', resolve);
    process.once('SIGTERM', resolve);
  });
  if (!model && demo.calls) throw Error('Unexpected model request during demo');
} finally {
  await demo.close();
}
