---
layout: post
title: "키로거 - 5397"
date: 2026-11-30 23:05:18 +0900
permalink: /coding-test/posts/boj-5397/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver II"]
description: "백준 5397번 문제 풀이 (Silver II)"
coding_test_id: "boj-5397"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/5397.%E2%80%85%ED%82%A4%EB%A1%9C%EA%B1%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/5397.%E2%80%85%ED%82%A4%EB%A1%9C%EA%B1%B0/%ED%82%A4%EB%A1%9C%EA%B1%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>창영이는 강산이의 비밀번호를 훔치기 위해서 강산이가&nbsp;사용하는 컴퓨터에 키로거를 설치했다. 며칠을 기다린 끝에 창영이는 강산이가 비밀번호 창에 입력하는 글자를 얻어냈다.</p>

<p>키로거는 사용자가 키보드를 누른 명령을 모두 기록한다. 따라서, 강산이가 비밀번호를 입력할 때, 화살표나 백스페이스를 입력해도&nbsp;정확한 비밀번호를 알아낼 수 있다.&nbsp;</p>

<p>강산이가 비밀번호 창에서 입력한 키가 주어졌을 때, 강산이의 비밀번호를 알아내는 프로그램을 작성하시오.&nbsp;강산이는 키보드로 입력한 키는 알파벳 대문자, 소문자, 숫자, 백스페이스, 화살표이다.</p>

### 입력 

 <p>첫째 줄에 테스트 케이스의 개수가 주어진다. 각 테스트 케이스는 한줄로 이루어져 있고, 강산이가 입력한 순서대로 길이가 L인 문자열이 주어진다. (1 ≤ L ≤ 1,000,000) 강산이가 백스페이스를 입력했다면, '-'가 주어진다. 이때 커서의 바로 앞에 글자가 존재한다면, 그 글자를 지운다. 화살표의 입력은 '&lt;'와 '&gt;'로 주어진다. 이때는 커서의 위치를 움직일 수 있다면, 왼쪽 또는 오른쪽으로 1만큼 움직인다. 나머지 문자는 비밀번호의 일부이다. 물론, 나중에 백스페이스를 통해서 지울 수는 있다. 만약 커서의 위치가 줄의 마지막이 아니라면, 커서 및 커서 오른쪽에 있는 모든 문자는 오른쪽으로 한 칸 이동한다.</p>

### 출력 

 <p>각 테스트 케이스에 대해서, 강산이의 비밀번호를 출력한다. 비밀번호의 길이는 항상 0보다 크다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final ArrayDeque<Character> left = new ArrayDeque<>();
	private static final ArrayDeque<Character> right = new ArrayDeque<>();
	private static final char moveLeft = '<';
	private static final char moveRight = '>';
	private static final char backSpace = '-';
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		int n = Integer.parseInt(br.readLine());
		var sb = new StringBuilder();
		while (n-- > 0) {
			char[] words = br.readLine().toCharArray();
			for(int i = 0; i < words.length; i++) {
				switch (words[i]) {
					case moveLeft -> {
						if(left.isEmpty()) continue;
						right.addFirst(left.removeLast());
					}
					case moveRight -> {
						if(right.isEmpty()) continue;
						left.addLast(right.removeFirst());
					}
					case backSpace -> {
						if(left.isEmpty()) continue;
						left.removeLast();
					}
					default -> {
						left.addLast(words[i]);
					}
				}
			}
			for(char target : left) {
				sb.append(target);
			}
			for(char target : right) {
				sb.append(target);
			}
			sb.append("\n");
			left.clear();
			right.clear();
		}
		System.out.println(sb);
	}
}
```
