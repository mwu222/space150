"""Home board patches: post on a friend's whiteboard from the lamp's friends panel.

Used by build_boards.py for both Main.dc.html and MainMobile.dc.html.
The board's logic already gives each lamp row a compose action (f.compose, f.composeLabel,
f.btn*, f.closed, f.sent); the design just doesn't show a button for it. This adds the same
round post button the profile menu's friends list uses, and keeps the post pop-up open while
you use it (it sits outside the lamp, so its clicks used to count as "clicked outside").
"""


def markup(s, n, sub):
    row_end = ('<span style="display: block; margin-top: 2px; font-size: 12px; font-weight: 700; color: {{f.noteFg}}">{{f.note}}</span>\n'
               '                      </span>\n'
               '                    </div>\n'
               '                  </div>\n'
               '                </sc-for>')
    s = sub(s, row_end, ROW_END, n, 1)
    # Mark the post pop-up so a click inside it doesn't close the friends panel.
    pop = '  <sc-if value="{{popOpen}}" hint-placeholder-val="{{ false }}">\n                <div style="position: fixed; inset: 0;'
    s = sub(s, pop, '  <sc-if value="{{popOpen}}" hint-placeholder-val="{{ false }}">\n                <div data-friend-compose="1" style="position: fixed; inset: 0;', n, 1)
    return s


ROW_END = '''<span style="display: block; margin-top: 2px; font-size: 12px; font-weight: 700; color: {{f.noteFg}}">{{f.note}}</span>
                      </span>
                      <button onClick="{{f.compose}}" aria-label="{{f.composeLabel}}" aria-disabled="{{f.closed}}" title="{{f.composeLabel}}" style="width: 40px; height: 40px; flex-shrink: 0; border: 1px solid {{f.btnBorder}}; border-radius: 50%; background: {{f.btnBg}}; display: flex; align-items: center; justify-content: center; padding: 0; opacity: {{f.btnOpacity}}; cursor: {{f.btnCursor}}">
                        <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="{{f.btnFg}}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h12l4 4v12H4z"></path><path d="M16 4v4h4"></path><path d="M8 14l6-6 2 2-6 6H8z"></path></svg>
                      </button>
                    </div>
                    <sc-if value="{{f.sent}}" hint-placeholder-val="{{ false }}">
                      <div role="status" style="margin: 6px 0 0 50px; font-size: 13px; color: #3E6B33">✓ {{f.sentKind}} posted on {{f.name}}’s whiteboard</div>
                    </sc-if>
                  </div>
                </sc-for>'''


def logic(s, n, sub):
    # Clicks inside the post pop-up aren't "outside" the friends panel.
    s = sub(s, "this._friendsAway = (ev) => { if (ev.target && ev.target.closest && ev.target.closest('.lampwrap')) return;",
            "this._friendsAway = (ev) => { if (ev.target && ev.target.closest && ev.target.closest('.lampwrap, [data-friend-compose]')) return;", n, 1)
    return s
