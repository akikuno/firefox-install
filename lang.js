const ids = ['title','intro','organize','tabs','add1','note','privacy','free'];
const byId = id => document.getElementById(id);
const messages = {
  en: ids.map(id => byId(id).textContent),
  ja: [
    'Firefox 用 ChatGPT 拡張機能',
    'パソコンの Firefox でこのページを開き、使いたい拡張機能を選んで追加を許可してください。2つを併用する場合は、1つずつ追加します。',
    'サイドバーでプロジェクトをフォルダーに整理し、よく使う項目にスターを付けたり、大切なチャットを固定したりできます。',
    'Ctrl＋クリック（Mac は ⌘＋クリック）で、今の画面を残したまま、プロジェクトやチャットを別のタブで開けます。',
    'Firefox に追加',
    '追加後は開いている ChatGPT のタブを再読み込みしてください。更新の確認には、このページのバージョン番号をご覧ください。',
    'Tab Opener の診断履歴はブラウザのセッション中に最大20件保存され、プロジェクトやチャットの URL パスを含む場合があります。',
    '無料 · Mozilla 署名済み'
  ],
  'zh-Hans': [
    '适用于 Firefox 的 ChatGPT 扩展',
    '请用桌面版 Firefox 打开此页，选择扩展并确认安装。两个扩展可分别安装，也可一起使用。',
    '在侧边栏中用文件夹整理项目，为常用项目加星，并置顶重要聊天。',
    '按住 Ctrl（Mac 上为 ⌘）并点击，在新标签页打开项目或聊天，保留当前页面。',
    '添加到 Firefox',
    '安装后请刷新已打开的 ChatGPT 标签页。如需检查更新，请返回此页核对版本号。',
    'Tab Opener 在当前浏览器会话中最多保留 20 条诊断记录，其中可能包含项目和聊天的 URL 路径。',
    '免费 · Mozilla 已签名'
  ],
  'zh-Hant': [
    '適用於 Firefox 的 ChatGPT 擴充套件',
    '請用電腦版 Firefox 開啟此頁，選擇套件並確認安裝。兩個套件可分別安裝，也可一起使用。',
    '在側邊欄中用資料夾整理專案，為常用專案加上星號，並釘選重要對話。',
    '按住 Ctrl（Mac 上為 ⌘）並點擊，在新分頁開啟專案或對話，保留目前的頁面。',
    '新增至 Firefox',
    '安裝後請重新載入已開啟的 ChatGPT 分頁。若要檢查更新，請回到此頁核對版本號。',
    'Tab Opener 在本次瀏覽器工作階段中最多保留 20 筆診斷紀錄，可能包含專案和對話的 URL 路徑。',
    '免費 · Mozilla 已簽署'
  ],
  ko: [
    'Firefox용 ChatGPT 확장 기능',
    '데스크톱 Firefox에서 이 페이지를 열고 원하는 확장 기능을 선택한 후 설치를 허용하세요. 두 기능을 함께 사용하려면 하나씩 추가하세요.',
    '사이드바에서 폴더로 프로젝트를 정리하고, 즐겨찾기에 별표를 표시하고, 중요한 채팅을 고정하세요.',
    'Ctrl 키(Mac에서는 ⌘)를 누른 채 클릭하면 현재 화면을 유지하면서 프로젝트나 채팅을 새 탭에서 열 수 있습니다.',
    'Firefox에 추가',
    '설치 후 열려 있는 ChatGPT 탭을 새로 고치세요. 업데이트를 확인하려면 이 페이지에서 버전을 비교하세요.',
    'Tab Opener는 브라우저 세션 중 진단 기록을 최대 20개 저장하며, 기록에는 프로젝트 및 채팅의 URL 경로가 포함될 수 있습니다.',
    '무료 · Mozilla 서명 완료'
  ]
};
function render(lang) {
  document.documentElement.lang = lang;
  byId('language').value = lang;
  ids.forEach((id,i) => { byId(id).textContent = messages[lang][i]; });
  byId('add2').textContent = byId('add1').textContent;
  document.title = byId('title').textContent + ' · akikuno';
}
const locale = new Intl.Locale(navigator.language);
render(locale.language === 'zh' ? (locale.maximize().script === 'Hant' ? 'zh-Hant' : 'zh-Hans')
  : Object.hasOwn(messages, locale.language) ? locale.language : 'en');
byId('language').addEventListener('change', e => render(e.target.value));
