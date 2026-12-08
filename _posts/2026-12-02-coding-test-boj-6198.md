---
layout: post
title: "옥상 정원 꾸미기 - 6198"
date: 2026-12-02 11:40:24 +0900
permalink: /coding-test/posts/boj-6198/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold V"]
description: "백준 6198번 문제 풀이 (Gold V)"
coding_test_id: "boj-6198"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/6198.%E2%80%85%EC%98%A5%EC%83%81%E2%80%85%EC%A0%95%EC%9B%90%E2%80%85%EA%BE%B8%EB%AF%B8%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/6198.%E2%80%85%EC%98%A5%EC%83%81%E2%80%85%EC%A0%95%EC%9B%90%E2%80%85%EA%BE%B8%EB%AF%B8%EA%B8%B0/%EC%98%A5%EC%83%81%E2%80%85%EC%A0%95%EC%9B%90%E2%80%85%EA%BE%B8%EB%AF%B8%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p><img alt="sook-001(1).jpg" src="https://upload.acmicpc.net/ca458f07-d3b3-436f-a996-49080935149a/-/preview/"></p>

<p>도시에는 N개의 빌딩이 있다.</p>

<p>빌딩 관리인들은 매우 성실 하기 때문에, 다른 빌딩의 옥상 정원을 벤치마킹 하고 싶어한다.</p>

<p>i번째 빌딩의 키가 h<sub>i</sub>이고, 모든 빌딩은 일렬로 서 있고 오른쪽으로만 볼 수 있다.</p>

<p>i번째 빌딩 관리인이 볼 수 있는 다른 빌딩의 옥상 정원은 i+1, i+2, .... , N이다.</p>

<p>그런데 자신이 위치한 빌딩보다 높거나 같은 빌딩이 있으면 그 다음에 있는 모든 빌딩의 옥상은 보지 못한다.</p>

<p>예) N=6, H = {10, 3, 7, 4, 12, 2}인 경우</p>

<pre>             = 
 =           = 
 =     -     = 
 =     =     =        -&gt; 관리인이 보는 방향
 =  -  =  =  =   
 =  =  =  =  =  = 
10  3  7  4  12 2     -&gt; 빌딩의 높이
[1][2][3][4][5][6]    -&gt; 빌딩의 번호</pre>

<ul>
<li>1번 관리인은 2, 3, 4번 빌딩의 옥상을 확인할 수 있다.</li>
<li>2번 관리인은 다른 빌딩의 옥상을 확인할 수 없다.</li>
<li>3번 관리인은 4번 빌딩의 옥상을 확인할 수 있다.</li>
<li>4번 관리인은 다른 빌딩의 옥상을 확인할 수 없다.</li>
<li>5번 관리인은 6번 빌딩의 옥상을 확인할 수 있다.</li>
<li>6번 관리인은 마지막이므로 다른 빌딩의 옥상을 확인할 수 없다.</li>
</ul>

<p>따라서, 관리인들이 옥상정원을 확인할 수 있는 총 수는 3 + 0 + 1 + 0 + 1 + 0 = 5이다.</p>

### 입력 

 <ul>
<li>첫 번째 줄에 빌딩의&nbsp;개수 N이 입력된다.(1 ≤ N ≤ 80,000)</li>
<li>두 번째 줄 부터 N+1번째 줄까지 각 빌딩의 높이가 h<sub>i</sub> 입력된다. (1 ≤ h<sub>i</sub> ≤ 1,000,000,000)</li>
</ul>

### 출력 

 <ul>
<li>각 관리인들이 벤치마킹이 가능한 빌딩의 수의 합을 출력한다.</li>
</ul>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		int n = Integer.parseInt(br.readLine()); // 빌딩의 개수
		int [] buildings = new int[n];
		for (int i = 0; i < n; i++) {
			buildings[i] = Integer.parseInt(br.readLine());
		}
		Stack<int[]> stack = new Stack<>();
		long answer = 0;
		for(int i = 0; i < n; i++){
			int height = buildings[i];
			if(stack.empty()) {
				stack.push(new int []{height, i});
				continue;
			}
			while(!stack.isEmpty() && stack.peek()[0] <= height) {
				answer += i - stack.pop()[1] - 1;
			}
			stack.push(new int []{height, i});
		}
		while(!stack.empty()){
			answer += n - stack.pop()[1] - 1;
		}
		System.out.println(answer);
	}
}
```
