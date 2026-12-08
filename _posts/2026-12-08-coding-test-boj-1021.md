---
layout: post
title: "회전하는 큐 - 1021"
date: 2026-12-08 10:18:37 +0900
permalink: /coding-test/posts/boj-1021/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver III"]
description: "백준 1021번 문제 풀이 (Silver III)"
coding_test_id: "boj-1021"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/1021.%E2%80%85%ED%9A%8C%EC%A0%84%ED%95%98%EB%8A%94%E2%80%85%ED%81%90) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/1021.%E2%80%85%ED%9A%8C%EC%A0%84%ED%95%98%EB%8A%94%E2%80%85%ED%81%90/%ED%9A%8C%EC%A0%84%ED%95%98%EB%8A%94%E2%80%85%ED%81%90.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>지민이는 N개의 원소를 포함하고 있는 양방향 순환 큐를 가지고 있다. 지민이는 이 큐에서 몇 개의 원소를 뽑아내려고 한다.</p>

<p>지민이는 이 큐에서 다음과 같은 3가지 연산을 수행할 수 있다.</p>

<ol>
<li>첫 번째 원소를 뽑아낸다. 이 연산을 수행하면, 원래 큐의 원소가 a<sub>1</sub>, ..., a<sub>k</sub>이었던 것이 a<sub>2</sub>, ..., a<sub>k</sub>와 같이 된다.</li>
<li>왼쪽으로 한 칸 이동시킨다. 이 연산을 수행하면, a<sub>1</sub>, ..., a<sub>k</sub>가 a<sub>2</sub>, ..., a<sub>k</sub>, a<sub>1</sub>이 된다.</li>
<li>오른쪽으로 한 칸 이동시킨다. 이 연산을 수행하면, a<sub>1</sub>, ..., a<sub>k</sub>가 a<sub>k</sub>, a<sub>1</sub>, ..., a<sub>k-1</sub>이 된다.</li>
</ol>

<p>큐에 처음에 포함되어 있던 수 N이 주어진다. 그리고 지민이가 뽑아내려고 하는 원소의 위치가 주어진다. (이 위치는 가장 처음 큐에서의 위치이다.) 이때, 그 원소를 주어진 순서대로 뽑아내는데 드는 2번, 3번 연산의 최솟값을 출력하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 큐의 크기 N과 뽑아내려고 하는 수의 개수 M이 주어진다. N은 50보다 작거나 같은 자연수이고, M은 N보다 작거나 같은 자연수이다. 둘째 줄에는 지민이가 뽑아내려고 하는 수의 위치가 순서대로 주어진다. 위치는 1보다 크거나 같고, N보다 작거나 같은 자연수이다.</p>

### 출력 

 <p>첫째 줄에 문제의 정답을 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		var n = Integer.parseInt(st.nextToken()); // 수의 개수
		var m = Integer.parseInt(st.nextToken()); // 뽑아내려는 수의 개수
		var deque = new LinkedList<Integer>();
		for(int i = 1; i <= n; i++) {
			deque.addLast(i);
		}
		st = new StringTokenizer(br.readLine());
		var queue = new LinkedList<Integer>();
		while(m-- > 0) {
			queue.addLast(Integer.parseInt(st.nextToken()));
		}
		var answer = 0;
		while(!queue.isEmpty()) {
			int cur = queue.pollFirst();
			int index = deque.indexOf(cur);
			int size = deque.size();
			if(index < size - index) {
				for(int i = 0; i < index; i++) {
					deque.addLast(deque.pollFirst());
				}
				answer += index;
				deque.pollFirst();
				continue;
			}
			answer += size - index;
			for(int i = 0; i < size - index; i++) {
				deque.addFirst(deque.pollLast());
			}
			deque.pollFirst();
		}
		System.out.println(answer);
	}
}
```
