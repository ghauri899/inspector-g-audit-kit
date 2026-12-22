const router = require('express').Router()
const sg = require('@sendgrid/mail')
const OpenAI = require('openai')
router.get('/admin/users', async (req, res) => {
  console.log('admin list', req.body)
  res.json(await db.user.findMany())
})
router.post('/users', requireAuth, async (req, res) => {
  logger.info(`created user ${req.body.email}`)
  // TODO: check tenant before create
  res.json({})
})
module.exports = router
