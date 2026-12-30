const ids = ['title','intro','organize','tabs','note','privacy','free','guardText','warmText','tileText'];
const byId = id => document.getElementById(id);
const messages = {
  en: ids.map(id => byId(id)?.textContent ?? ''),
  ja: [
    'Chrome・Firefox 用 ChatGPT・AI チャット拡張機能',
    '使いたいブラウザでこのページを開き、拡張機能を選んでください。複数を一緒に使えます。',
    'サイドバーでプロジェクトをフォルダーに整理し、よく使う項目にスターを付けたり、大切なチャットを固定したりできます。',
    'Ctrl＋クリック（Mac は ⌘＋クリック）で、今の画面を残したまま、プロジェクトやチャットを別のタブで開けます。',
    '追加後は ChatGPT などの AI チャットのタブを再読み込みしてください。Firefox で「手動更新」と表示される場合は、旧版を削除せずにこのページから追加し直してください。',
    'Tab Opener の診断履歴はセッション中に最大20件保存されます。URL パス、プロジェクト ID、会話 ID は記録しません。',
    '無料 · Firefox 版は Mozilla 署名済み',
    'ChatGPT、Claude、Gemini などの AI チャットでの誤送信を防ぎます。Enter で改行し、Ctrl＋Enter（Mac は ⌘＋Enter）で送信します。',
    '開いているChatGPTやClaudeのタブを使い回し、ページの読み込みを待たずに新しいチャットを始められます。読み込み時間の記録（任意）はブラウザ内にだけ保存されます。',
    'Firefoxのブックマークツールバーを、新しいタブとホームにサイトのアイコンとして並べます。フォルダーごとにグループになり、サイトはワンクリックで、グループはまとめて開けます。Firefoxのブックマーク同期を使えば、どのPCでも同じ内容になります。'
  ],
  'zh-Hans': [
    '适用于 Chrome 和 Firefox 的 ChatGPT 与 AI 聊天扩展',
    '用要安装扩展的桌面浏览器打开本页。可以同时使用多个扩展。',
    '在侧边栏中用文件夹整理项目，为常用项目加星，并置顶重要聊天。',
    '按住 Ctrl（Mac 上为 ⌘）并点击，在新标签页打开项目或聊天，保留当前页面。',
    '安装后请重新加载 ChatGPT 等 AI 聊天标签页。标注为手动更新的 Firefox 扩展可在此重新添加，无需卸载。',
    'Tab Opener 每次会话最多保留 20 条诊断记录，不记录网址路径、项目 ID 或对话 ID。',
    '免费 · Firefox 版已由 Mozilla 签名',
    '防止在 ChatGPT、Claude、Gemini 等 AI 聊天中误发送。按 Enter 换行，按 Ctrl＋Enter（Mac 上为 ⌘＋Enter）发送。',
    '重复使用已打开的 ChatGPT 或 Claude 标签页，无需等待页面加载即可开始新聊天。可选的加载时间记录仅保存在浏览器中。',
    '在 Firefox 的新标签页和主页上，以网站图标显示书签工具栏，每个文件夹为一组。单击即可打开网站，也可一次打开整组。使用 Firefox 书签同步，每台电脑都会显示相同的内容。'
  ],
  'zh-Hant': [
    '適用於 Chrome 和 Firefox 的 ChatGPT 與 AI 聊天擴充功能',
    '請使用要安裝擴充功能的桌面瀏覽器開啟本頁。可同時使用多款擴充功能。',
    '在側邊欄中用資料夾整理專案，為常用專案加上星號，並釘選重要對話。',
    '按住 Ctrl（Mac 上為 ⌘）並點擊，在新分頁開啟專案或對話，保留目前的頁面。',
    '安裝後請重新載入 ChatGPT 等 AI 聊天分頁。標示為手動更新的 Firefox 擴充功能可在此重新新增，無須移除。',
    'Tab Opener 每次工作階段最多保留 20 筆診斷紀錄，不記錄網址路徑、專案 ID 或對話 ID。',
    '免費 · Firefox 版已由 Mozilla 簽署',
    '防止在 ChatGPT、Claude、Gemini 等 AI 聊天中誤送訊息。按 Enter 換行，按 Ctrl＋Enter（Mac 上為 ⌘＋Enter）送出。',
    '重複使用已開啟的 ChatGPT 或 Claude 分頁，不必等待頁面載入即可開始新對話。可選的載入時間紀錄只保存在瀏覽器中。',
    '在 Firefox 的新分頁和首頁上，以網站圖示顯示書籤工具列，每個資料夾為一組。按一下即可開啟網站，也能一次開啟整個群組。使用 Firefox 書籤同步，每台電腦都會顯示相同的內容。'
  ],
  ko: [
    'Chrome 및 Firefox용 ChatGPT·AI 채팅 확장 프로그램',
    '사용할 데스크톱 브라우저로 이 페이지를 여세요. 여러 확장 프로그램을 함께 사용할 수 있습니다.',
    '사이드바에서 폴더로 프로젝트를 정리하고, 즐겨찾기에 별표를 표시하고, 중요한 채팅을 고정하세요.',
    'Ctrl 키(Mac에서는 ⌘)를 누른 채 클릭하면 현재 화면을 유지하면서 프로젝트나 채팅을 새 탭에서 열 수 있습니다.',
    '설치 후 ChatGPT 등 AI 채팅 탭을 새로고침하세요. 수동 업데이트로 표시된 Firefox 확장 프로그램은 삭제하지 않고 여기에서 다시 추가하세요.',
    'Tab Opener는 세션당 진단 기록을 최대 20개 보관하며 URL 경로, 프로젝트 ID 및 대화 ID를 기록하지 않습니다.',
    '무료 · Firefox 버전은 Mozilla 서명 완료',
    'ChatGPT, Claude, Gemini 등 AI 채팅에서 실수로 전송하는 것을 막아 줍니다. Enter로 줄을 바꾸고 Ctrl+Enter(Mac에서는 ⌘+Enter)로 전송합니다.',
    '열려 있는 ChatGPT 또는 Claude 탭을 다시 사용해 페이지 로딩을 기다리지 않고 새 채팅을 시작합니다. 선택 사항인 로딩 시간 기록은 브라우저에만 저장됩니다.',
    'Firefox 북마크 도구 모음을 새 탭과 홈 페이지에 사이트 아이콘으로 표시하며, 폴더마다 하나의 그룹이 됩니다. 클릭 한 번으로 사이트를 열거나 그룹 전체를 한꺼번에 열 수 있습니다. Firefox 북마크 동기화를 사용하면 모든 PC에서 같은 내용이 표시됩니다.'
  ]
};
const updates = {
  en: ['Automatic updates', 'Manual updates'],
  ja: ['自動更新対応', '手動更新'],
  'zh-Hans': ['支持自动更新', '手动更新'],
  'zh-Hant': ['支援自動更新', '手動更新'],
  ko: ['자동 업데이트 지원', '수동 업데이트']
};
function render(lang) {
  const parallel=byId('parallelText');
  if(parallel) parallel.textContent=({
    ja:'ChatGPT で拡張機能アイコンを押すと、1つのタブで最大6つの会話を並べられます。単独でも使えます。Project Dock と併用するとフォルダーから選べます。配置は端末内に保存します。',
    'zh-Hans':'在 ChatGPT 点击扩展图标，在同一标签页并排使用最多 6 个聊天。可独立使用，也可从 Project Dock 文件夹选择。布局保存在本机。',
    'zh-Hant':'在 ChatGPT 點選擴充功能圖示，在同一分頁並排使用最多 6 個對話。可獨立使用，也可從 Project Dock 資料夾選取。版面儲存在本機。',
    ko:'ChatGPT에서 확장 아이콘을 누르면 한 탭에서 최대 6개 대화를 볼 수 있습니다. 단독으로 사용하거나 Project Dock 폴더에서 선택하세요. 배치는 이 기기에 저장됩니다.'
  })[lang] || 'Open ChatGPT and click the extension icon to use up to six chats in one tab. Works on its own or with Project Dock folders. Saved layouts stay on this device.';
  document.documentElement.lang = lang;
  byId('language').value = lang;
  ids.forEach((id,i) => { const el = byId(id); if (el) el.textContent = messages[lang][i]; });
  const dockLink=byId('add1');
  const [major,minor]=(dockLink?.lastElementChild.textContent.match(/\d+/g)||[]).map(Number);
  if(major>1 || (major===1 && minor>=9)){
    byId('organize').textContent+=' '+(({
      ja:'Firefox 版は並列表示を内蔵。フォルダーの「並べて開く」から最大6件を選べます。Parallel の追加は不要です。',
      'zh-Hans':'Firefox 版内置并排显示功能，可从文件夹选择最多 6 个项目。无需另装 Parallel。',
      'zh-Hant':'Firefox 版內建並排顯示功能，能從資料夾選擇最多 6 個專案。無須另裝 Parallel。',
      ko:'Firefox에서는 폴더에서 최대 6개 프로젝트를 나란히 열 수 있습니다. Parallel을 따로 설치할 필요가 없습니다.'
    })[lang] || 'Open up to six projects side by side from a folder in Firefox. No separate Parallel installation needed.');
    if(parallel)parallel.textContent=lang==='ja'?'並列表示だけを使いたい方向けの単体版です。Firefox 版 Project Dock にも同じ機能が含まれます。保存した配置は別々に管理されます。':parallel.textContent;
  }
  const labels = updates[lang];
  ['add1','add2','add3','add4','add5','add6'].forEach(id => {
    const link = byId(id);
    if (!link) return;
    const mode = link.dataset.updates === 'auto' ? labels[0] : labels[1];
    const version = link.lastElementChild.textContent.split(' · ')[0];
    link.lastElementChild.textContent = version + ' · ' + mode;
  });
  document.title = byId('title').textContent + ' · akikuno';
}
const locale = new Intl.Locale(navigator.language);
render(locale.language === 'zh' ? (locale.maximize().script === 'Hant' ? 'zh-Hant' : 'zh-Hans')
  : Object.hasOwn(messages, locale.language) ? locale.language : 'en');
byId('language').addEventListener('change', e => render(e.target.value));
