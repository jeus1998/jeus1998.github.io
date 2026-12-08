---
layout: post
title: "애너그램 만들기 - 1919"
date: 2026-11-30 14:38:19 +0900
permalink: /coding-test/posts/boj-1919/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Bronze II"]
description: "백준 1919번 문제 풀이 (Bronze II)"
coding_test_id: "boj-1919"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Bronze/1919.%E2%80%85%EC%95%A0%EB%84%88%EA%B7%B8%EB%9E%A8%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Bronze/1919.%E2%80%85%EC%95%A0%EB%84%88%EA%B7%B8%EB%9E%A8%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0/%EC%95%A0%EB%84%88%EA%B7%B8%EB%9E%A8%E2%80%85%EB%A7%8C%EB%93%A4%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>두 영어 단어가 철자의 순서를 뒤바꾸어 같아질 수 있을 때, 그러한 두 단어를 서로 애너그램 관계에 있다고 한다. 예를 들면 occurs 라는 영어 단어와 succor 는 서로 애너그램 관계에 있는데, occurs의 각 문자들의 순서를 잘 바꾸면 succor이 되기 때문이다.</p>

<p>한 편, dared와 bread는 서로 애너그램 관계에 있지 않다. 하지만 dared에서 맨 앞의 d를 제거하고, bread에서 제일 앞의 b를 제거하면, ared와 read라는 서로 애너그램 관계에 있는 단어가 남게 된다.</p>

<p>두 개의 영어 단어가 주어졌을 때, 두 단어가 서로 애너그램 관계에 있도록 만들기 위해서 제거해야 하는 최소 개수의 문자 수를 구하는 프로그램을 작성하시오. 문자를 제거할 때에는 아무 위치에 있는 문자든지 제거할 수 있다.</p>

### 입력 

 <p>첫째 줄과 둘째 줄에 영어 단어가 소문자로 주어진다. 각각의 길이는 1,000자를 넘지 않으며, 적어도 한 글자로 이루어진 단어가 주어진다.</p>

### 출력 

 <p>첫째 줄에 답을 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	public static void main(String[] args) throws IOException {
		var br =  new BufferedReader(new InputStreamReader(System.in));
		String str1 = br.readLine();
		String str2 = br.readLine();
		int[] str1Array = new int['z' - 'a' + 1];
		int[] str2Array = new int['z' - 'a' + 1];
		for(int i = 0; i < str1.length(); i++) {
			str1Array[str1.charAt(i) - 'a']++;
		}
		for(int i = 0; i < str2.length(); i++) {
			str2Array[str2.charAt(i) - 'a']++;
		}
		int answer = 0;
		for(int i = 0; i < str1Array.length; i++) {
			answer += Math.abs(str1Array[i] - str2Array[i]);
		}
		System.out.println(answer);
	}
}
```
