---
layout: default
title: 홈
post_calendar: true
---
<section class="hero">
  <div class="hero-copy">
    <p class="eyebrow"><span class="status-dot"></span> DEVELOPER · NOTES</p>
    <h1>배우고 만들며<br><em>기록합니다.</em></h1>
    <p class="hero-intro">개발하면서 만난 문제와 배운 내용을 정리합니다.<br>작은 기록이 다음 걸음을 더 쉽게 만들어주니까요.</p>
    <a class="text-link" href="{{ '/about/' | relative_url }}">블로그 소개 <span aria-hidden="true">→</span></a>
  </div>
  <div class="hero-art" aria-hidden="true"><div class="orbit orbit-one"></div><div class="orbit orbit-two"></div><div class="orbit orbit-three"></div><span class="hero-symbol">{<br><b>;</b><br>}</span><span class="hero-caption">LEARN / BUILD / SHARE</span></div>
</section>
{% include post-calendar.html %}
<section class="posts-section" aria-labelledby="posts-heading">
  <div class="section-heading"><div><p class="eyebrow">THE JOURNAL</p><h2 id="posts-heading">최근 기록</h2></div><button type="button" class="clear-day" hidden>날짜 해제 ×</button></div>
  <form class="post-search" role="search" data-post-search>
    <label class="visually-hidden" for="post-search-input">글 검색</label>
    <input id="post-search-input" type="search" placeholder="제목, 내용, 카테고리로 검색" autocomplete="off">
    <span class="search-icon" aria-hidden="true">⌕</span>
  </form>
  <section class="category-directory-link" aria-label="카테고리 찾아보기">
    <div><p class="eyebrow">BROWSE BY CATEGORY</p><h2>주제별로 기록 보기</h2><p>상위 분류와 하위 분류를 따라 관심 있는 글을 찾아보세요.</p></div>
    <a href="{{ '/categories/' | relative_url }}">전체 카테고리 보기 <span aria-hidden="true">→</span></a>
  </section>
  <div class="section-heading post-results-heading"><h2 data-results-heading>모든 글</h2><span class="post-count" data-post-count aria-live="polite">{{ site.posts.size }}개의 글</span></div>
  <div class="post-list" data-post-list data-post-pagination data-page-size="10">
    {% comment %}Order the full list before the browser filters or paginates it.{% endcomment %}
    {% assign all_posts = site.posts %}
    {% capture activity_index %}
      {%- for entry in all_posts -%}
        {%- capture key -%}{% include post-time.html post=entry sort_key="activity" %}{%- endcapture -%}
        {{- key | strip -}}:{{ forloop.index0 }}|
      {%- endfor -%}
    {% endcapture %}
    {% assign newest_first = activity_index | split: '|' | sort | reverse %}
    {% for item in newest_first %}
      {% assign position = item | split: ':' | last | plus: 0 %}
      {% assign entry = all_posts[position] %}
      {% include post-row.html post=entry %}
    {% endfor %}
  </div>
  <p class="empty-state" data-no-results hidden>검색 결과가 없습니다. 다른 검색어를 입력해 보세요.</p>
  <nav class="post-pagination" aria-label="글 목록 페이지" data-pagination hidden></nav>
</section>
<section class="note-card"><span class="note-icon" aria-hidden="true">✳</span><div><p class="eyebrow">A SMALL REMINDER</p><p>완벽한 글보다, 계속 쓰는 기록.</p></div><span class="note-spark" aria-hidden="true">✦</span></section>
