---
layout: default
title: 소개
permalink: /about/
---
<article class="about-page">
  <p class="eyebrow">ABOUT THIS SPACE</p>
  <h1>안녕하세요,<br><em>jeus1998입니다.</em></h1>
  <p class="about-lead">배운 것을 정리하고, 만든 것을 돌아보는 개발 블로그입니다.</p>
  <div class="prose">
    <h2>여기에는</h2>
    <ul>
      <li>CS 기초부터 소프트웨어 아키텍처, 개발 도구와 기술까지 공부하며 알게 된 내용을 기록합니다.</li>
      <li>프로젝트에서 마주친 문제와 해결 과정, 그 과정에서 한 선택과 배움을 정리합니다.</li>
      <li>시간이 지난 뒤 다시 읽어도 맥락을 이해하고 활용할 수 있도록 기록을 쌓아갑니다.</li>
    </ul>
    <p>아직 배우는 중이라 틀리거나 부족한 내용이 있을 수 있습니다. 더 나은 방법을 찾으면 글도 함께 고쳐 나가겠습니다.</p>
    <h2>Jeus Log 동기화 구조</h2>
    <p>Jeus Log는 두 곳에서 작성한 내용을 각각의 원본에 맞는 자동화로 가져옵니다. Study Record는 Notion에서 관리하고, 코딩테스트 풀이는 GitHub 저장소에서 관리합니다.</p>
    <figure class="sync-architecture-figure">
      <img src="{{ '/assets/images/jeuslog-sync-architecture.svg' | relative_url }}" alt="Notion의 Study Record와 jeus1998/coding-test 저장소가 각각 GitHub Actions 동기화를 거쳐 Jeus Log GitHub Pages에 게시되는 구조">
      <figcaption>각 기록은 원본에서 작성하고, 자동 동기화 작업이 블로그에 반영합니다.</figcaption>
    </figure>
    <ul>
      <li><strong>Study Record:</strong> Notion에서 작성·수정한 페이지와 카테고리를 정기적으로 블로그에 동기화합니다.</li>
      <li><strong>코딩테스트:</strong> <a href="https://github.com/jeus1998/coding-test" target="_blank" rel="noreferrer">jeus1998/coding-test</a> 저장소의 풀이가 업데이트되면 README와 Java 코드를 블로그에 반영합니다.</li>
      <li><strong>게시:</strong> 동기화된 글과 카테고리는 Jeus Log GitHub Pages에 공개됩니다.</li>
    </ul>
    <p><a href="https://github.com/jeus1998" target="_blank" rel="noreferrer">GitHub에서 만나기 ↗</a></p>
  </div>
</article>
