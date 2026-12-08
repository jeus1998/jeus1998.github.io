---
layout: post
title: "스택 수열 - 1874"
date: 2026-12-01 14:40:08 +0900
permalink: /coding-test/posts/boj-1874/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver II"]
description: "백준 1874번 문제 풀이 (Silver II)"
coding_test_id: "boj-1874"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/1874.%E2%80%85%EC%8A%A4%ED%83%9D%E2%80%85%EC%88%98%EC%97%B4) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/1874.%E2%80%85%EC%8A%A4%ED%83%9D%E2%80%85%EC%88%98%EC%97%B4/%EC%8A%A4%ED%83%9D%E2%80%85%EC%88%98%EC%97%B4.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>스택 (stack)은 기본적인 자료구조 중 하나로, 컴퓨터 프로그램을 작성할 때 자주 이용되는 개념이다. 스택은 자료를 넣는 (push) 입구와 자료를 뽑는 (pop) 입구가 같아 제일 나중에 들어간 자료가 제일 먼저 나오는 (LIFO, Last in First out) 특성을 가지고 있다.</p>

<p>1부터 n까지의 수를 스택에 넣었다가 뽑아 늘어놓음으로써, 하나의 수열을 만들 수 있다. 이때, 스택에 push하는 순서는 반드시 오름차순을 지키도록 한다고 하자. 임의의 수열이 주어졌을 때 스택을 이용해 그 수열을 만들 수 있는지 없는지, 있다면 어떤 순서로 push와 pop 연산을 수행해야 하는지를 알아낼 수 있다. 이를 계산하는 프로그램을 작성하라.</p>

### 입력 

 <p>첫 줄에 n (1 ≤ n ≤ 100,000)이 주어진다. 둘째 줄부터 n개의 줄에는 수열을 이루는 1이상 n이하의 정수가 하나씩 순서대로 주어진다. 물론 같은 정수가 두 번 나오는 일은 없다.</p>

### 출력 

 <p>입력된 수열을 만들기 위해 필요한 연산을 한 줄에 한 개씩 출력한다. push연산은 +로, pop 연산은 -로 표현하도록 한다. 불가능한 경우 NO를 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br = new  BufferedReader(new InputStreamReader(System.in));
		int n = Integer.parseInt(br.readLine());
		Queue<Integer> q = new LinkedList<>();
		for(int i = 0; i < n; i++) {
			q.add(Integer.parseInt(br.readLine()));
		}
		Stack<Integer> st = new Stack<>();
		int cur = 1;
		int count = 0;
		var sb = new StringBuilder();
		for(int i = 0; i < n; i++) {
			int num = q.poll();
			while(cur < num + 1) {
				st.push(cur++);
				sb.append("+").append("\n");
				count++;
			}
			if(!st.isEmpty() && st.peek() == num) {
				st.pop();
				sb.append("-").append("\n");
				count++;
			}
		}
		if(count == n * 2) System.out.println(sb);
		else System.out.println("NO");
	}
}
```
