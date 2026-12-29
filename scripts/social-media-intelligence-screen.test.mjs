import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const SKILL = new URL('../journalism-core/skills/social-media-intelligence/SKILL.md', import.meta.url);

// Each account posts one text, one minute apart. Prints the cluster sizes.
const RUN = `
import json
texts = json.load(sys.stdin)
start = datetime(2026, 12, 1, tzinfo=timezone.utc)
posts = [{"author": f"account{i}", "text": text, "time": start + timedelta(minutes=i), "url": f"post{i}"}
         for i, text in enumerate(texts)]
print(json.dumps([len(cluster) for cluster in similar_text_clusters(posts)]))
`;

function screen(texts) {
  const code = [...readFileSync(SKILL, 'utf8').matchAll(/```python\n([\s\S]*?)```/gu)]
    .map((match) => match[1])
    .find((block) => block.includes('def similar_text_clusters'));
  assert.ok(code, 'the similar-text sample is missing');
  const result = spawnSync('python3', ['-c', code + RUN], {
    input: JSON.stringify(texts),
    encoding: 'utf8',
    env: { ...process.env, PYTHONUTF8: '1' },
  });
  assert.equal(result.status, 0, result.stderr);
  return { sizes: JSON.parse(result.stdout), message: result.stderr.trim() };
}

test('the similar-text screen finds near copies and reports the posts that it skips', () => {
  const long = 'the city council will cut the school lunch program for every student in the district '
    + 'unless parents speak up about it at the meeting on tuesday night so share this post with your '
    + 'friends and neighbors and call your council member this week';
  assert.deepEqual(screen([`breaking ${long}`, long, `${long} please`]), { sizes: [3], message: '' });

  const chinese = '市议会下周将取消全区所有学生的免费午餐计划请大家转发并联系您的议员';
  assert.deepEqual(
    screen([chinese, `${chinese}！`, `https://example.com/a${chinese}`]),
    { sizes: [3], message: '' },
  );

  const english = 'share this before the vote on tuesday';
  const japanese = ['@東京ニュース速報', '@大阪グルメ案内所', '@北海道旅行日記帳'];
  assert.deepEqual(screen(japanese.map((handle) => `${handle} ${english}`)), { sizes: [3], message: '' });

  const russian = 'город закрывает школьные столовые уже со вторника';
  const handles = ['@иван_петров', '@мария_соколова', 'https://пример.рф/новости'];
  assert.deepEqual(screen(handles.map((handle) => `${handle} ${russian}`)), { sizes: [3], message: '' });

  // A link can have such characters in its own path.
  const pages = ['北京_历史', '上海市', '广州市/地理'].map((page) => `https://zh.wikipedia.org/wiki/${page}`);
  assert.deepEqual(screen(pages.map((page) => `${chinese} ${page}`)), { sizes: [3], message: '' });
  const thai = 'https://th.wikipedia.org/wiki/ประเทศไทยและจังหวัดเชียงใหม่';
  assert.deepEqual(screen(['一', '二', '三'].map((word) => `${word} ${thai}`)), {
    sizes: [],
    message: '3 posts were too short to compare',
  });
  assert.deepEqual(
    screen([chinese, `https://example.com/p/a/${chinese}`, `https://example.com/p/b/${chinese}`]),
    { sizes: [3], message: '' },
  );
  for (const post of ['市议会下周将取消学生免费午餐计划', `市议会，${chinese}`]) {
    assert.deepEqual(
      screen([post, `https://example.com/p/a/${post}`, `https://example.com/p/b/${post}`]),
      { sizes: [3], message: '' },
      post,
    );
  }

  assert.deepEqual(screen(['good morning', 'good morning', 'good morning']), {
    sizes: [],
    message: '3 posts were too short to compare',
  });
});
