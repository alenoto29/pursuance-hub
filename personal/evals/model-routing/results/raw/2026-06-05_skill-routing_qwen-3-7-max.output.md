Let me first understand the project structure and conventions before drafting.

<function_calls>
<invoke name="shell">
<parameter name="command">ls -la /Users/alessandro.noto/pursuance-hub/</parameter>
</invoke>
</function_calls>
<invoke name="shell">
<parameter name="command">find /Users/alessandro.noto/pursuance-hub -maxdepth 3 -type f | head -40</parameter>
</invoke>