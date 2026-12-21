---
layout: post
title: "숨바꼭질 - 1697"
date: 2026-12-21 17:50:49 +0900
permalink: /coding-test/posts/boj-1697/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 1697번 문제 풀이 (Silver I)"
coding_test_id: "boj-1697"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/1697.%E2%80%85%EC%88%A8%EB%B0%94%EA%BC%AD%EC%A7%88) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/1697.%E2%80%85%EC%88%A8%EB%B0%94%EA%BC%AD%EC%A7%88/%EC%88%A8%EB%B0%94%EA%BC%AD%EC%A7%88.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>수빈이는 동생과&nbsp;숨바꼭질을 하고 있다. 수빈이는 현재 점 N(0 ≤ N ≤ 100,000)에 있고, 동생은 점 K(0 ≤ K ≤ 100,000)에&nbsp;있다.&nbsp;수빈이는 걷거나 순간이동을 할 수 있다. 만약, 수빈이의 위치가 X일 때 걷는다면 1초 후에 X-1 또는 X+1로 이동하게 된다. 순간이동을 하는 경우에는 1초 후에 2*X의 위치로 이동하게 된다.</p>

<p>수빈이와 동생의 위치가 주어졌을 때, 수빈이가 동생을 찾을 수 있는 가장 빠른 시간이 몇 초 후인지 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫 번째 줄에 수빈이가 있는 위치 N과 동생이 있는 위치 K가 주어진다.&nbsp;N과 K는 정수이다.</p>

### 출력 

 <p>수빈이가 동생을 찾는 가장 빠른 시간을 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static int [] arx = {-1,1,2};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken()); // 수빈이의 위치
		int k = Integer.parseInt(st.nextToken()); // 동생의 위치
		int [] map = new int [200001];
		Arrays.fill(map, -1);
		map[n] = 0;
		Queue<Integer> queue = new LinkedList<>();
		queue.add(n);
		while(!queue.isEmpty()) {
			int cur =  queue.poll();
			for(int i = 0; i < 3; i++) {
				int nx = i != 2 ? cur + arx[i] : cur * arx[i];
				if(nx < 0 || nx > 200000) continue;
				if(map[nx] != -1) continue;
				map[nx] = map[cur] + 1;
				queue.add(nx);
			}
		}
		System.out.println(map[k]);
	}
}
```
